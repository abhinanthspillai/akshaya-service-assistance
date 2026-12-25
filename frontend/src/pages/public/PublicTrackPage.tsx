import { translateApiError } from '../../utils/i18n';
import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../../lib/api';
import { formatStatus } from '../../utils/format';
import { getStatusColorClass } from '../../utils/statusColors';
import { useLanguage } from '../../contexts/LanguageContext';
import { Search, ShieldCheck, ArrowLeft } from 'lucide-react';

interface PublicTrackData {
  tracking_code: string;
  service_name: string;
  status: string;
  submitted_at: string | null;
  updated_at: string;
  completed_at: string | null;
}

export function PublicTrackPage() {
  const { lang, toggleLang, t } = useLanguage();
  const { code: urlCode } = useParams<{ code?: string }>();
  const [code, setCode] = useState(urlCode || '');
  const [result, setResult] = useState<PublicTrackData | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const lookup = async (targetCode: string) => {
    const trimmed = targetCode.trim();
    if (!trimmed) return;
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const res = await api.get(`/public/track/${encodeURIComponent(trimmed)}`);
      setResult(res.data);
    } catch (err: any) {
      setError(translateApiError(err, 'err.code.TRACKING_NOT_FOUND', lang));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (urlCode) {
      setCode(urlCode);
      lookup(urlCode);
    }
  }, [urlCode]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    lookup(code);
  };

  return (
    <div className="min-h-screen bg-mono-bg py-12 px-4">
      <div className="max-w-xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <Link to="/" className="inline-flex items-center gap-1.5 text-sm text-mono-muted hover:text-mono-text">
            <ArrowLeft size={16} /> Back to SAHAYA
          </Link>
          <button
            onClick={toggleLang}
            className="px-3 py-1 rounded-xl border border-mono-border bg-white text-xs font-semibold text-mono-text"
          >
            {lang === 'en' ? 'മലയാളം' : 'English'}
          </button>
        </div>

        <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 sm:p-8 space-y-5">
          <div className="flex items-center gap-2">
            <ShieldCheck size={22} className="text-mono-text" />
            <h1 className="text-2xl font-bold text-mono-text">{t('public.trackTitle')}</h1>
          </div>
          <p className="text-xs text-mono-muted">
            Public tracking displays only service name, status, and timestamps. No personal data is shown.
          </p>

          <form onSubmit={handleSubmit} className="flex gap-2">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3 top-3 text-mono-muted" />
              <input
                type="text"
                required
                placeholder={t('public.trackPlaceholder')}
                value={code}
                onChange={(e) => setCode(e.target.value)}
                className="w-full pl-9 pr-3 py-2.5 rounded-xl border border-mono-border text-sm font-mono"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2.5 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold disabled:opacity-50"
            >
              {loading ? 'Checking...' : 'Track'}
            </button>
          </form>

          {error && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
              {error}
            </div>
          )}

          {result && (
            <div className="rounded-2xl border border-mono-border bg-mono-surface p-5 space-y-3">
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs text-mono-muted">{result.tracking_code}</span>
                <span className={`px-3 py-1 rounded-full text-xs font-bold border ${getStatusColorClass(result.status)}`}>
                  {formatStatus(result.status)}
                </span>
              </div>
              <div className="text-lg font-bold text-mono-text">{result.service_name}</div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-xs text-mono-muted pt-2 border-t border-mono-border">
                <div>
                  <div className="font-semibold text-mono-text">{t('status.SUBMITTED')}</div>
                  <div>{result.submitted_at ? new Date(result.submitted_at).toLocaleString() : '—'}</div>
                </div>
                <div>
                  <div className="font-semibold text-mono-text">{t('citizen.lastUpdated')}</div>
                  <div>{new Date(result.updated_at).toLocaleString()}</div>
                </div>
                <div>
                  <div className="font-semibold text-mono-text">{t('status.COMPLETED')}</div>
                  <div>{result.completed_at ? new Date(result.completed_at).toLocaleString() : '—'}</div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
