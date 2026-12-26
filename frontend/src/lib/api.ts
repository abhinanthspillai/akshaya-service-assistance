import axios from 'axios';

const rawApiUrl = (import.meta.env.VITE_API_URL as string | undefined)?.trim().replace(/\/+$/, '') || '';

export const api = axios.create({
  baseURL: rawApiUrl
    ? (rawApiUrl.endsWith('/api/v1') ? rawApiUrl : `${rawApiUrl}/api/v1`)
    : '/api/v1',
  timeout: 25_000,
});

export interface ServerWakeState {
  waking: boolean;
  attempt: number;
  maxAttempts: number;
}

type WakeListener = (state: ServerWakeState) => void;

const wakeListeners = new Set<WakeListener>();
let wakeState: ServerWakeState = { waking: false, attempt: 0, maxAttempts: 3 };

function setWakeState(next: ServerWakeState) {
  wakeState = next;
  wakeListeners.forEach((fn) => fn(wakeState));
}

export function getServerWakeState(): ServerWakeState {
  return wakeState;
}

export function subscribeServerWakeState(listener: WakeListener): () => void {
  wakeListeners.add(listener);
  listener(wakeState);
  return () => {
    wakeListeners.delete(listener);
  };
}

const MAX_COLD_START_RETRIES = 3;
const RETRY_DELAYS_MS = [2000, 5000, 10000];

function isTransientColdStartError(error: unknown): boolean {
  const err = error as {
    code?: string;
    response?: { status?: number };
  };
  if (!err?.response) {
    return true; // Network error or timeout
  }
  const status = err.response.status ?? 0;
  return status === 502 || status === 503 || status === 504;
}

api.interceptors.response.use(
  (response) => {
    if (wakeState.waking) {
      setWakeState({ waking: false, attempt: 0, maxAttempts: MAX_COLD_START_RETRIES });
    }
    return response;
  },
  async (error) => {
    const config = (error?.config || {}) as {
      __retryCount?: number;
      __retryDelayMs?: number;
      __disableColdRetry?: boolean;
    };

    if (config.__disableColdRetry || !isTransientColdStartError(error)) {
      if (wakeState.waking) {
        setWakeState({ waking: false, attempt: 0, maxAttempts: MAX_COLD_START_RETRIES });
      }
      return Promise.reject(error);
    }

    const retryCount = config.__retryCount ?? 0;
    if (retryCount >= MAX_COLD_START_RETRIES) {
      setWakeState({ waking: false, attempt: 0, maxAttempts: MAX_COLD_START_RETRIES });
      return Promise.reject(error);
    }

    const nextAttempt = retryCount + 1;
    config.__retryCount = nextAttempt;
    setWakeState({
      waking: true,
      attempt: nextAttempt,
      maxAttempts: MAX_COLD_START_RETRIES,
    });

    const delayMs =
      typeof config.__retryDelayMs === 'number'
        ? config.__retryDelayMs
        : RETRY_DELAYS_MS[retryCount] ?? 10000;
    if (delayMs > 0) {
      await new Promise((resolve) => setTimeout(resolve, delayMs));
    }
    return api.request(config as Parameters<typeof api.request>[0]);
  }
);

// In-memory cache for GET requests to eliminate navigation buffer and make route switching instant
interface CacheEntry {
  data: unknown;
  status: number;
  statusText: string;
  headers: Record<string, unknown>;
  timestamp: number;
}

const getCache = new Map<string, CacheEntry>();
const CACHE_TTL_MS = 30_000; // 30 seconds cache for rapid navigation

export function clearApiCache(prefix?: string) {
  if (!prefix) {
    getCache.clear();
  } else {
    for (const key of getCache.keys()) {
      if (key.includes(prefix)) {
        getCache.delete(key);
      }
    }
  }
}

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  // Any mutation (POST, PUT, DELETE, PATCH) invalidates cache
  const method = (config.method || 'get').toLowerCase();
  if (method !== 'get') {
    clearApiCache();
  }

  return config;
});

// Custom get wrapper to serve instantly from getCache when available
const originalGet = api.get;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
(api as any).get = async function (url: string, config?: any) {
  const noCache = config?.headers?.['Cache-Control'] === 'no-cache' || config?.params?.noCache;
  const cacheKey = `${url}?${JSON.stringify(config?.params || {})}`;

  if (!noCache && getCache.has(cacheKey)) {
    const entry = getCache.get(cacheKey)!;
    if (Date.now() - entry.timestamp < CACHE_TTL_MS) {
      return {
        data: entry.data,
        status: entry.status,
        statusText: entry.statusText,
        headers: entry.headers,
        config: config || {},
      };
    }
    getCache.delete(cacheKey);
  }

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const response: any = await originalGet.call(api, url, config);
  if (!noCache && response.status >= 200 && response.status < 300) {
    getCache.set(cacheKey, {
      data: response.data,
      status: response.status,
      statusText: response.statusText,
      headers: response.headers,
      timestamp: Date.now(),
    });
  }
  return response;
};

export interface User {
  id: string;
  email: string;
  role: string;
  full_name?: string;
  phone?: string;
  address_text?: string;
  centre_id?: string;
  approval_status?: string;
  photo_url?: string;
}