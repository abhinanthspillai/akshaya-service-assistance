import { describe, expect, it, vi } from 'vitest';
import { api, getServerWakeState, subscribeServerWakeState } from './api';
import { TRANSLATIONS } from '../utils/i18n';

describe('API cold-start retry and wake-up state', () => {
  it('retries up to 3 times on transient cold-start failure and emits waking state', async () => {
    const seenStates: Array<{ waking: boolean; attempt: number }> = [];
    const unsubscribe = subscribeServerWakeState((s) =>
      seenStates.push({ waking: s.waking, attempt: s.attempt })
    );

    let calls = 0;
    const origAdapter = api.defaults.adapter;
    api.defaults.adapter = async (config) => {
      calls += 1;
      if (calls <= 2) {
        const err = new Error('timeout of 25000ms exceeded') as Error & {
          code?: string;
          config?: unknown;
        };
        err.code = 'ECONNABORTED';
        err.config = config;
        throw err;
      }
      return {
        data: { access_token: 'ok-token' },
        status: 200,
        statusText: 'OK',
        headers: {},
        config,
      };
    };

    try {
      const res = await api.post(
        '/auth/login',
        new URLSearchParams({ username: 'a@b.com', password: 'pw' }),
        { __retryDelayMs: 0 } as Record<string, unknown>
      );
      expect(res.status).toBe(200);
      expect(res.data.access_token).toBe('ok-token');
      expect(calls).toBe(3);
      expect(seenStates.some((s) => s.waking && s.attempt === 1)).toBe(true);
      expect(seenStates.some((s) => s.waking && s.attempt === 2)).toBe(true);
      expect(getServerWakeState().waking).toBe(false);
      expect(TRANSLATIONS['server.wakingUp'].en).toContain('Server is waking up, retrying');
      expect(TRANSLATIONS['server.wakingUp'].ml.trim().length).toBeGreaterThan(0);
    } finally {
      api.defaults.adapter = origAdapter;
      unsubscribe();
    }
  });

  it('stops retrying after 3 failed attempts', async () => {
    let calls = 0;
    const origAdapter = api.defaults.adapter;
    api.defaults.adapter = async (config) => {
      calls += 1;
      const err = new Error('Service Unavailable') as Error & {
        config?: unknown;
        response?: { status: number; data: unknown };
      };
      err.config = config;
      err.response = { status: 503, data: { detail: 'Waking up' } };
      throw err;
    };

    try {
      await expect(
        api.get('/auth/me', { __retryDelayMs: 0 } as Record<string, unknown>)
      ).rejects.toThrow();
      expect(calls).toBe(4); // initial attempt + 3 retries
      expect(getServerWakeState().waking).toBe(false);
    } finally {
      api.defaults.adapter = origAdapter;
      vi.restoreAllMocks();
    }
  });
});
