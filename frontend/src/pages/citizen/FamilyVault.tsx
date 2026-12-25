import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { tVisit } from '../../utils/i18n';
import { Users, FolderLock, Trash2, Download, Upload, Plus, Loader2 } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

interface FamilyMember {
  id: string;
  full_name: string;
  relationship: string;
  date_of_birth: string | null;
  gender: string | null;
  id_number_masked: string | null;
}

interface VaultDocument {
  id: string;
  family_member_id: string | null;
  document_type: string;
  original_filename: string;
  content_type: string;
  size_bytes: number;
  expiry_date: string | null;
  created_at: string;
}

export function FamilyVault() {
  const { t } = useLanguage();
  const [members, setMembers] = useState<FamilyMember[]>([]);
  const [docs, setDocs] = useState<VaultDocument[]>([]);
  const [usedBytes, setUsedBytes] = useState(0);
  const [quotaBytes, setQuotaBytes] = useState(50 * 1024 * 1024);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Family form
  const [fullName, setFullName] = useState('');
  const [relationship, setRelationship] = useState('SPOUSE');
  const [dob, setDob] = useState('');
  const [idMasked, setIdMasked] = useState('');

  // Vault upload form
  const [docType, setDocType] = useState('');
  const [docMemberId, setDocMemberId] = useState('');
  const [expiryDate, setExpiryDate] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [famRes, vaultRes] = await Promise.all([
        api.get('/family-members/'),
        api.get('/vault/documents'),
      ]);
      setMembers(famRes.data || []);
      setDocs(vaultRes.data?.items || []);
      setUsedBytes(vaultRes.data?.used_bytes || 0);
      setQuotaBytes(vaultRes.data?.quota_bytes || 50 * 1024 * 1024);
    } catch {
      setError(t('err.loadFamilyVault'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const handleAddMember = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      await api.post('/family-members/', {
        full_name: fullName,
        relationship,
        date_of_birth: dob || null,
        id_number_masked: idMasked || null,
      });
      setFullName('');
      setDob('');
      setIdMasked('');
      await loadAll();
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to add family member.');
    }
  };

  const handleDeleteMember = async (id: string) => {
    try {
      await api.delete(`/family-members/${id}`);
      await loadAll();
    } catch {
      setError(t('err.deleteFamilyMember'));
    }
  };

  const handleUploadVaultDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !docType.trim()) return;
    setUploading(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('document_type', docType.trim());
      if (docMemberId) fd.append('family_member_id', docMemberId);
      if (expiryDate) fd.append('expiry_date', expiryDate);
      fd.append('file', file);
      await api.post('/vault/documents', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setDocType('');
      setExpiryDate('');
      setFile(null);
      await loadAll();
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Failed to upload document to vault.');
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteDoc = async (id: string) => {
    try {
      await api.delete(`/vault/documents/${id}`);
      await loadAll();
    } catch {
      setError(t('err.deleteVaultDoc'));
    }
  };

  const handleDownloadDoc = async (doc: VaultDocument) => {
    try {
      const res = await api.get(`/vault/documents/${doc.id}/download`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const a = document.createElement('a');
      a.href = url;
      a.download = doc.original_filename;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch {
      setError(t('err.downloadVaultDoc'));
    }
  };

  const usedMb = (usedBytes / (1024 * 1024)).toFixed(2);
  const quotaMb = (quotaBytes / (1024 * 1024)).toFixed(0);
  const pct = Math.min(100, Math.round((usedBytes / Math.max(quotaBytes, 1)) * 100));

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader2 className="animate-spin text-mono-text" size={32} />
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 space-y-8">
      {error && (
        <div className="p-4 rounded-2xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {/* Family Members */}
      <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-5">
        <div className="flex items-center gap-2">
          <Users size={20} className="text-mono-text" />
          <h2 className="text-xl font-bold text-mono-text">{tVisit('family.title')}</h2>
        </div>

        <form onSubmit={handleAddMember} className="grid grid-cols-1 sm:grid-cols-5 gap-3 items-end">
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('auth.fullName')}</label>
            <input type="text" required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('family.relationship')}</label>
            <select value={relationship} onChange={(e) => setRelationship(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm bg-white">
              <option value="SPOUSE">{t('family.spouse')}</option>
              <option value="CHILD">{t('family.child')}</option>
              <option value="PARENT">{t('family.parent')}</option>
              <option value="OTHER">{t('family.other')}</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('family.dob')}</label>
            <input type="date" value={dob} onChange={(e) => setDob(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('family.maskedIdOptional')}</label>
            <input type="text" placeholder={t('family.maskedIdPlaceholder')} value={idMasked} onChange={(e) => setIdMasked(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm" />
          </div>
          <button type="submit" className="px-4 py-2 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold flex items-center justify-center gap-1.5">
            <Plus size={16} /> {tVisit('family.addMember')}
          </button>
        </form>

        <div className="divide-y divide-mono-border">
          {members.length === 0 ? (
            <p className="text-sm text-mono-muted py-4">{t('family.noMembers')}</p>
          ) : (
            members.map((m) => (
              <div key={m.id} className="py-3 flex items-center justify-between text-sm">
                <div>
                  <span className="font-semibold text-mono-text">{m.full_name}</span>
                  <span className="ml-2 px-2 py-0.5 rounded-full text-xs bg-mono-surface border border-mono-border">{m.relationship}</span>
                  {m.date_of_birth && <span className="ml-2 text-xs text-mono-muted">DOB: {m.date_of_birth}</span>}
                  {m.id_number_masked && <span className="ml-2 text-xs font-mono text-mono-muted">{m.id_number_masked}</span>}
                </div>
                <button onClick={() => handleDeleteMember(m.id)} className="text-rose-600 hover:text-rose-700 p-1.5">
                  <Trash2 size={16} />
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Private Document Vault */}
      <div className="bg-white rounded-3xl border border-mono-border shadow-sm p-6 space-y-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <div className="flex items-center gap-2">
              <FolderLock size={20} className="text-mono-text" />
              <h2 className="text-xl font-bold text-mono-text">{tVisit('vault.title')}</h2>
            </div>
            <p className="text-xs text-mono-muted mt-1">{tVisit('vault.privateNotice')}</p>
          </div>
          <div className="text-xs font-medium text-mono-muted">
            Storage: {usedMb} MB / {quotaMb} MB ({pct}%)
          </div>
        </div>

        <form onSubmit={handleUploadVaultDoc} className="grid grid-cols-1 sm:grid-cols-5 gap-3 items-end">
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('vault.documentType')}</label>
            <input type="text" required placeholder={t('vault.docTypePlaceholder')} value={docType} onChange={(e) => setDocType(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('vault.person')}</label>
            <select value={docMemberId} onChange={(e) => setDocMemberId(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm bg-white">
              <option value="">{tVisit('family.selfApplicant')}</option>
              {members.map((m) => (
                <option key={m.id} value={m.id}>{m.full_name} ({m.relationship})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('vault.expiryOptional')}</label>
            <input type="date" value={expiryDate} onChange={(e) => setExpiryDate(e.target.value)} className="w-full rounded-xl border border-mono-border px-3 py-2 text-sm" />
          </div>
          <div>
            <label className="block text-xs text-mono-muted mb-1">{t('vault.filePdfImage')}</label>
            <input type="file" required accept=".pdf,.jpg,.jpeg,.png,.webp" onChange={(e) => setFile(e.target.files?.[0] || null)} className="w-full text-xs" />
          </div>
          <button type="submit" disabled={uploading} className="px-4 py-2 rounded-xl bg-mono-text text-mono-bg text-sm font-semibold flex items-center justify-center gap-1.5 disabled:opacity-50">
            <Upload size={16} /> {tVisit('vault.uploadDocument')}
          </button>
        </form>

        <div className="divide-y divide-mono-border">
          {docs.length === 0 ? (
            <p className="text-sm text-mono-muted py-4">{t('vault.empty')}</p>
          ) : (
            docs.map((d) => {
              const owner = members.find((m) => m.id === d.family_member_id);
              return (
                <div key={d.id} className="py-3 flex items-center justify-between text-sm">
                  <div>
                    <span className="font-semibold text-mono-text">{d.document_type}</span>
                    <span className="ml-2 text-xs text-mono-muted">({d.original_filename})</span>
                    <span className="ml-2 px-2 py-0.5 rounded-full text-xs bg-mono-surface border border-mono-border">
                      {owner ? owner.full_name : 'Self'}
                    </span>
                    {d.expiry_date && <span className="ml-2 text-xs text-amber-700">Expires: {d.expiry_date}</span>}
                  </div>
                  <div className="flex items-center gap-2">
                    <button onClick={() => handleDownloadDoc(d)} className="text-mono-text hover:opacity-75 p-1.5">
                      <Download size={16} />
                    </button>
                    <button onClick={() => handleDeleteDoc(d.id)} className="text-rose-600 hover:text-rose-700 p-1.5">
                      <Trash2 size={16} />
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}
