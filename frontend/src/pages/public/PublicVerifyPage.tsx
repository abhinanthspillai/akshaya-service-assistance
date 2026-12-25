import { translateApiError } from '../../utils/i18n';
import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../../lib/api';
import { useLanguage } from '../../contexts/LanguageContext';
import { CheckCircle2, XCircle, ShieldCheck, ArrowLeft, Upload } from 'lucide-react';

interface PublicVerifyData {
  verified: boolean;
  verification_code: string;
  file_sha256: string;
  hash_match: boolean | null;
  service_name: string;
  issued_at: string;
  disclaimer: string;
}

export function PublicVerifyPage() {
  const { lang, toggleLang, t } = useLanguage();
  const { code: urlCode } = useParams<{ code?: string }>();
  const [code, setCode] = useState(urlCode || '');
  const [result, setResult] = useState<PublicVerifyData | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [localHashMatch, setLocalHashMatch] = useState<boolean | null>(null);

  const lookup = async (targetCode: string) => {
    const trimmed = targetCode.trim();
    if (!trimmed) return;
    setLoading(true);
    setError('');
    setResult(null);
    setLocalHashMatch(null);
    try {
      const res = await api.get(`/public/verify/${encodeURIComponent(trimmed)}`);
      setResult(res.data);
    } catch (err: any) {
      setError(translateApiError(err, 'err.code.VERIFY_NOT_FOUND', lang));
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

  const handleFileHashCheck = async (file: File | undefined) => {
    if (!file || !result) return;
    const buf = await file.arrayBuffer();
    const digest = await window.crypto.subtle.digest('SHA-256', buf);
    const hex = Array.from(new Uint8Array(digest))
      .map((b) => b.toString(16).padStart(2, '0'))
      .join('');
    setLocalHashMatch(hex.toLowerCase() === result.file_sha256.toLowerCase());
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
            <ShieldCheck size={22} className="text-emerald-700" />
            <h1 className="text-2xl font-bold text-mono-text">{t('public.verifyTitle')}</h1>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              lookup(code);
            }}
            className="flex gap-2"
          >
            <input
              type="text"
              required
              placeholder={t('public.verifyPlaceholder')}
              value={code}
              onChange={(e) => setCode(e.target.value)}
              className="flex-1 px-3 py-2.5 rounded-xl border border-mono-border text-sm font-mono"
            />
            <button
              type="submit"
              disabled={loading}
              className="px-5 py-2.5 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold disabled:opacity-50"
            >
              {loading ? 'Verifying...' : 'Verify'}
            </button>
          </form>

          {error && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
              {error}
            </div>
          )}

          {result && (
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50/50 p-5 space-y-3">
              <div className="flex items-center gap-2 text-emerald-800 font-bold">
                <CheckCircle2 size={20} /> Issued Through SAHAYA
              </div>
              <div className="text-sm text-mono-text">
                <strong>{t('public.serviceLabel')}</strong> {result.service_name}
              </div>
              <div className="text-xs text-mono-muted">
                <strong>{t('public.issuedAtLabel')}</strong> {new Date(result.issued_at).toLocaleString()}
              </div>
              <div className="text-xs font-mono break-all text-mono-muted">
                <strong>SHA-256:</strong> {result.file_sha256}
              </div>

              <div className="pt-2 border-t border-emerald-200 space-y-2">
                <label className="block text-xs font-semibold text-mono-text">
                  Optional: Check your downloaded file against this SHA-256 hash
                </label>
                <label className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-white border border-mono-border text-xs font-medium cursor-pointer">
                  <Upload size={14} /> Select PDF/Image to Compare Hash
                  <input
                    type="file"
                    className="hidden"
                    onChange={(e) => handleFileHashCheck(e.target.files?.[0])}
                  />
                </label>
                {localHashMatch !== null && (
                  <div className={`text-xs font-bold flex items-center gap-1.5 ${localHashMatch ? 'text-emerald-700' : 'text-rose-700'}`}>
                    {localHashMatch ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
                    {localHashMatch ? 'File SHA-256 matches!' : 'File SHA-256 does NOT match!'}
                  </div>
                )}
              </div>

              <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 text-xs">
                {result.disclaimer}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
