import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { Plus, Trash2 } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

interface SchemeItem {
  id: string;
  title_en: string;
  department: string;
  category: string;
  official_source_url: string;
  last_verified_at: string;
  is_demo: boolean;
}

interface RuleItem {
  id: string;
  scheme_id: string | null;
  service_id: string | null;
  question_key: string;
  question_text_en: string;
  answer_type: string;
  rule_operator: string;
  expected_value: string;
}

export function SchemesAdmin() {
  const { t } = useLanguage();
  const [schemes, setSchemes] = useState<SchemeItem[]>([]);
  const [rules, setRules] = useState<RuleItem[]>([]);
  const [titleEn, setTitleEn] = useState('');
  const [descEn, setDescEn] = useState('');
  const [department, setDepartment] = useState('');
  const [category, setCategory] = useState('');
  const [sourceUrl, setSourceUrl] = useState('https://kerala.gov.in');
  const [verifiedAt, setVerifiedAt] = useState(new Date().toISOString().slice(0, 10));
  const [isDemo, setIsDemo] = useState(false);

  // Rule form
  const [ruleSchemeId, setRuleSchemeId] = useState('');
  const [qKey, setQKey] = useState('');
  const [qText, setQText] = useState('');
  const [ansType, setAnsType] = useState('NUMBER');
  const [op, setOp] = useState('LTE');
  const [expVal, setExpVal] = useState('');

  const loadData = async () => {
    try {
      const [sRes, rRes] = await Promise.all([
        api.get('/admin/schemes'),
        api.get('/admin/eligibility-rules'),
      ]);
      setSchemes(sRes.data || []);
      setRules(rRes.data || []);
      if (!ruleSchemeId && sRes.data?.length > 0) setRuleSchemeId(sRes.data[0].id);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const createScheme = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/admin/schemes', {
      title_en: titleEn,
      description_en: descEn,
      department,
      category,
      official_source_url: sourceUrl,
      last_verified_at: verifiedAt,
      is_demo: isDemo,
    });
    setTitleEn('');
    setDescEn('');
    await loadData();
  };

  const deleteScheme = async (id: string) => {
    await api.delete(`/admin/schemes/${id}`);
    await loadData();
  };

  const createRule = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ruleSchemeId) return;
    await api.post('/admin/eligibility-rules', {
      scheme_id: ruleSchemeId,
      question_key: qKey,
      question_text_en: qText,
      answer_type: ansType,
      rule_operator: op,
      expected_value: expVal,
    });
    setQKey('');
    setQText('');
    setExpVal('');
    await loadData();
  };

  const deleteRule = async (id: string) => {
    await api.delete(`/admin/eligibility-rules/${id}`);
    await loadData();
  };

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 space-y-8">
      <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-4">
        <h2 className="text-xl font-bold text-mono-text">{t('admin.manageSchemes')}</h2>
        <form onSubmit={createScheme} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input type="text" required placeholder={t('admin.schemeTitleEn')} value={titleEn} onChange={(e) => setTitleEn(e.target.value)} className="rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <input type="text" required placeholder={t('admin.department')} value={department} onChange={(e) => setDepartment(e.target.value)} className="rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <input type="text" required placeholder={t('admin.category')} value={category} onChange={(e) => setCategory(e.target.value)} className="rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <input type="url" required placeholder={t('admin.officialSourceUrl')} value={sourceUrl} onChange={(e) => setSourceUrl(e.target.value)} className="rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <input type="date" required value={verifiedAt} onChange={(e) => setVerifiedAt(e.target.value)} className="rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <label className="inline-flex items-center gap-2 text-xs text-mono-muted px-2">
            <input type="checkbox" checked={isDemo} onChange={(e) => setIsDemo(e.target.checked)} />
            Label as Demo Data
          </label>
          <textarea required placeholder={t('admin.descriptionEn')} value={descEn} onChange={(e) => setDescEn(e.target.value)} className="sm:col-span-2 rounded-xl border border-mono-border px-3 py-2 text-sm" />
          <button type="submit" className="px-4 py-2 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold flex items-center justify-center gap-1.5">
            <Plus size={16} /> Add Scheme
          </button>
        </form>

        <div className="divide-y divide-mono-border">
          {schemes.map((s) => (
            <div key={s.id} className="py-2.5 flex items-center justify-between text-sm">
              <div>
                <strong>{s.title_en}</strong> · <span className="text-xs text-mono-muted">{s.department} / {s.category} (Verified: {s.last_verified_at})</span>
              </div>
              <button onClick={() => deleteScheme(s.id)} className="text-rose-600 p-1">
                <Trash2 size={16} />
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-4">
        <h2 className="text-xl font-bold text-mono-text">{t('admin.manageEligibilityRules')}</h2>
        <form onSubmit={createRule} className="grid grid-cols-1 sm:grid-cols-6 gap-2 items-end">
          <select value={ruleSchemeId} onChange={(e) => setRuleSchemeId(e.target.value)} className="rounded-xl border border-mono-border px-2.5 py-2 text-xs bg-white">
            {schemes.map((s) => (
              <option key={s.id} value={s.id}>{s.title_en}</option>
            ))}
          </select>
          <input type="text" required placeholder={t('admin.ruleKeyPlaceholder')} value={qKey} onChange={(e) => setQKey(e.target.value)} className="rounded-xl border border-mono-border px-2.5 py-2 text-xs" />
          <input type="text" required placeholder={t('admin.questionEn')} value={qText} onChange={(e) => setQText(e.target.value)} className="rounded-xl border border-mono-border px-2.5 py-2 text-xs" />
          <select value={ansType} onChange={(e) => setAnsType(e.target.value)} className="rounded-xl border border-mono-border px-2.5 py-2 text-xs bg-white">
            <option value="BOOLEAN">BOOLEAN</option>
            <option value="NUMBER">NUMBER</option>
            <option value="TEXT">TEXT</option>
            <option value="SELECT">SELECT</option>
          </select>
          <div className="flex gap-1">
            <select value={op} onChange={(e) => setOp(e.target.value)} className="rounded-xl border border-mono-border px-2 py-2 text-xs bg-white">
              <option value="EQ">EQ</option>
              <option value="NEQ">NEQ</option>
              <option value="LTE">LTE</option>
              <option value="GTE">GTE</option>
              <option value="LT">LT</option>
              <option value="GT">GT</option>
              <option value="IN">IN</option>
            </select>
            <input type="text" required placeholder={t('admin.value')} value={expVal} onChange={(e) => setExpVal(e.target.value)} className="w-full rounded-xl border border-mono-border px-2 py-2 text-xs" />
          </div>
          <button type="submit" className="px-3 py-2 rounded-xl bg-mono-text text-mono-bg text-xs font-semibold">
            Add Rule
          </button>
        </form>

        <div className="divide-y divide-mono-border">
          {rules.map((r) => (
            <div key={r.id} className="py-2 flex items-center justify-between text-xs">
              <span>
                <strong>{r.question_key}</strong> ({r.answer_type} {r.rule_operator} {r.expected_value}) — {r.question_text_en}
              </span>
              <button onClick={() => deleteRule(r.id)} className="text-rose-600 p-1">
                <Trash2 size={14} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
