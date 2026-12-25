import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { tVisit } from '../../utils/i18n';
import { Search, ExternalLink, CheckCircle2, XCircle, HelpCircle, Loader2 } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

interface SchemeItem {
  id: string;
  title_en: string;
  title_ml: string | null;
  description_en: string;
  department: string;
  category: string;
  official_source_url: string;
  last_verified_at: string;
  is_demo: boolean;
}

interface EligibilityQuestion {
  id: string;
  question_key: string;
  question_text_en: string;
  answer_type: 'BOOLEAN' | 'NUMBER' | 'TEXT' | 'SELECT';
  is_required: boolean;
}

interface EligibilityResult {
  status: 'likely_eligible' | 'likely_not_eligible' | 'cannot_tell';
  reasons: string[];
  guidance_only: boolean;
}

export function SchemeDirectory() {
  const { t } = useLanguage();
  const [schemes, setSchemes] = useState<SchemeItem[]>([]);
  const [q, setQ] = useState('');
  const [category, setCategory] = useState('');
  const [includeDemo, setIncludeDemo] = useState(false);
  const [loading, setLoading] = useState(true);

  const [activeSchemeId, setActiveSchemeId] = useState<string | null>(null);
  const [questions, setQuestions] = useState<EligibilityQuestion[]>([]);
  const [answers, setAnswers] = useState<Record<string, string | boolean>>({});
  const [result, setResult] = useState<EligibilityResult | null>(null);

  const fetchSchemes = async () => {
    setLoading(true);
    try {
      const res = await api.get('/schemes/', {
        params: {
          q: q || undefined,
          category: category || undefined,
          include_demo: includeDemo,
        },
      });
      setSchemes(res.data || []);
    } catch {
      setSchemes([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSchemes();
  }, [includeDemo]);

  const openChecker = async (schemeId: string) => {
    setActiveSchemeId(schemeId);
    setAnswers({});
    setResult(null);
    try {
      const res = await api.get('/eligibility/questions', { params: { scheme_id: schemeId } });
      setQuestions(res.data || []);
    } catch {
      setQuestions([]);
    }
  };

  const handleCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeSchemeId) return;
    try {
      const res = await api.post('/eligibility/check', {
        scheme_id: activeSchemeId,
        answers,
      });
      setResult(res.data);
    } catch {
      // ignore
    }
  };

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 space-y-6">
      <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-4">
        <h1 className="text-2xl font-bold text-mono-text">{tVisit('schemes.title')}</h1>
        <p className="text-xs text-mono-muted">{tVisit('schemes.guidanceOnly')}</p>

        <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-center">
          <div className="sm:col-span-2 relative">
            <Search size={16} className="absolute left-3 top-2.5 text-mono-muted" />
            <input
              type="text"
              placeholder={t('schemes.searchPlaceholder')}
              value={q}
              onChange={(e) => setQ(e.target.value)}
              className="w-full pl-9 pr-3 py-2 rounded-xl border border-mono-border text-sm"
            />
          </div>
          <input
            type="text"
            placeholder={t('schemes.categoryPlaceholder')}
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-2 rounded-xl border border-mono-border text-sm"
          />
          <button
            onClick={fetchSchemes}
            className="px-4 py-2 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold"
          >
            Search
          </button>
        </div>

        <label className="inline-flex items-center gap-2 text-xs text-mono-muted cursor-pointer">
          <input
            type="checkbox"
            checked={includeDemo}
            onChange={(e) => setIncludeDemo(e.target.checked)}
          />
          Show Demo Schemes (off by default)
        </label>
      </div>

      {loading ? (
        <div className="flex justify-center py-12">
          <Loader2 className="animate-spin text-mono-text" size={28} />
        </div>
      ) : schemes.length === 0 ? (
        <div className="bg-white rounded-3xl border border-mono-border p-8 text-center text-sm text-mono-muted">
          No schemes match your filters.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {schemes.map((s) => (
            <div key={s.id} className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="text-lg font-bold text-mono-text">{s.title_en}</h3>
                  <p className="text-xs text-mono-muted">{s.department} · {s.category}</p>
                </div>
                {s.is_demo && (
                  <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-amber-50 text-amber-800 border border-amber-200">
                    {tVisit('schemes.demoBadge')}
                  </span>
                )}
              </div>
              <p className="text-sm text-mono-text/80">{s.description_en}</p>
              <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-mono-border text-xs">
                <div className="flex items-center gap-3 text-mono-muted">
                  <span>{tVisit('schemes.lastVerified')}: <strong>{s.last_verified_at}</strong></span>
                  <a
                    href={s.official_source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-indigo-700 hover:underline font-medium"
                  >
                    {tVisit('schemes.officialSource')} <ExternalLink size={12} />
                  </a>
                </div>
                <button
                  onClick={() => openChecker(s.id)}
                  className="px-3 py-1.5 rounded-xl bg-mono-text text-mono-bg font-semibold"
                >
                  {tVisit('schemes.checkEligibility')}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {activeSchemeId && (
        <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-mono-text">{tVisit('schemes.checkEligibility')}</h2>
            <button onClick={() => setActiveSchemeId(null)} className="text-xs text-mono-muted hover:underline">
              Close
            </button>
          </div>
          <p className="text-xs text-mono-muted">{tVisit('schemes.guidanceOnly')}</p>

          <form onSubmit={handleCheck} className="space-y-4">
            {questions.length === 0 ? (
              <p className="text-sm text-mono-muted">{t('schemes.noQuestions')}</p>
            ) : (
              questions.map((qn) => (
                <div key={qn.id} className="space-y-1">
                  <label className="block text-sm font-medium text-mono-text">
                    {qn.question_text_en} {qn.is_required && <span className="text-rose-600">*</span>}
                  </label>
                  {qn.answer_type === 'BOOLEAN' ? (
                    <select
                      value={String(answers[qn.question_key] ?? '')}
                      onChange={(e) => setAnswers((p) => ({ ...p, [qn.question_key]: e.target.value }))}
                      className="rounded-xl border border-mono-border px-3 py-2 text-sm bg-white"
                    >
                      <option value="">{t('common.selectEllipsis')}</option>
                      <option value="true">{t('common.yes')}</option>
                      <option value="false">{t('common.no')}</option>
                    </select>
                  ) : (
                    <input
                      type={qn.answer_type === 'NUMBER' ? 'number' : 'text'}
                      value={String(answers[qn.question_key] ?? '')}
                      onChange={(e) => setAnswers((p) => ({ ...p, [qn.question_key]: e.target.value }))}
                      className="w-full max-w-md rounded-xl border border-mono-border px-3 py-2 text-sm"
                    />
                  )}
                </div>
              ))
            )}
            <button type="submit" className="px-4 py-2 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold">
              Evaluate Eligibility
            </button>
          </form>

          {result && (
            <div
              className={`p-4 rounded-2xl border text-sm space-y-1 ${
                result.status === 'likely_eligible'
                  ? 'bg-emerald-50 border-emerald-200 text-emerald-800'
                  : result.status === 'likely_not_eligible'
                  ? 'bg-rose-50 border-rose-200 text-rose-800'
                  : 'bg-amber-50 border-amber-200 text-amber-800'
              }`}
            >
              <div className="font-bold flex items-center gap-2">
                {result.status === 'likely_eligible' && <CheckCircle2 size={18} />}
                {result.status === 'likely_not_eligible' && <XCircle size={18} />}
                {result.status === 'cannot_tell' && <HelpCircle size={18} />}
                {result.status.replace(/_/g, ' ').toUpperCase()}
              </div>
              <ul className="list-disc pl-5 text-xs">
                {result.reasons.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
