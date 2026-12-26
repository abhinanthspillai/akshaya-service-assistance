import { useEffect, useState } from 'react';
import { Loader2 } from 'lucide-react';
import { subscribeServerWakeState, type ServerWakeState } from '../../lib/api';
import { useLanguage } from '../../contexts/LanguageContext';

export function ServerWakeBanner() {
  const { t } = useLanguage();
  const [wakeState, setWakeState] = useState<ServerWakeState>({
    waking: false,
    attempt: 0,
    maxAttempts: 3,
  });

  useEffect(() => {
    return subscribeServerWakeState(setWakeState);
  }, []);

  if (!wakeState.waking) {
    return null;
  }

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed top-3 left-1/2 -translate-x-1/2 z-50 flex items-center gap-2 rounded-full bg-amber-100 border border-amber-300 px-4 py-2 text-xs font-semibold text-amber-900 shadow-md"
    >
      <Loader2 className="h-3.5 w-3.5 animate-spin" />
      <span>
        {t('server.wakingUp')} ({wakeState.attempt}/{wakeState.maxAttempts})...
      </span>
    </div>
  );
}
