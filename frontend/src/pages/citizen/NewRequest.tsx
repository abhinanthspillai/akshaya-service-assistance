import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../../lib/api';
import { Loader2, ArrowLeft, CheckCircle2, ChevronRight, FileCheck, Building2, Send, UploadCloud } from 'lucide-react';
import { AxiosError } from 'axios';
import clsx from 'clsx';
import { DocumentUpload, type DocumentUploadStatus } from '../../components/documents/DocumentUpload';
import { formatFee } from '../../utils/format';
import { tVisit } from '../../utils/i18n';
import { useLanguage } from '../../contexts/LanguageContext';

interface ServiceDetail {
  id: string;
  name: string;
  code: string;
  description: string;
  service_type: string;
  base_fee: number | string | null;
  document_requirements: Array<{
    id: string;
    name: string;
    description: string | null;
    requirement_type: string;
    conditional_rule: string | null;
    max_file_size_bytes: number | null;
    allowed_file_types: Array<{ mime_type: string }>;
  }>;
  interaction_requirements: Array<{
    id: string;
    name: string;
    is_mandatory: boolean;
  }>;
}

interface Centre {
  id: string;
  name: string;
  code: string;
  district: string;
  pincode?: string;
  distance_km?: number;
}

interface RequestDocument {
  id: string;
  original_filename: string;
  status: string;
  employee_remarks: string | null;
  requirement_id: string;
  size_bytes: number;
}

type Step = 'requirements' | 'centre' | 'documents' | 'review';

export function NewRequest() {
  const { t } = useLanguage();
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  const [service, setService] = useState<ServiceDetail | null>(null);
  const [centres, setCentres] = useState<Centre[]>([]);
  const [documents, setDocuments] = useState<RequestDocument[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const [currentStep, setCurrentStep] = useState<Step>('requirements');
  const [requestId, setRequestId] = useState<string | null>(null);
  const [selectedCentreId, setSelectedCentreId] = useState<string | null>(null);
  
  const [isProcessing, setIsProcessing] = useState(false);
  const [stagedFiles, setStagedFiles] = useState<Record<string, File>>({});
  const [docStatuses, setDocStatuses] = useState<Record<string, DocumentUploadStatus>>({});
  const [docErrors, setDocErrors] = useState<Record<string, string>>({});
  const [familyMembers, setFamilyMembers] = useState<Array<{ id: string; full_name: string; relationship: string }>>([]);
  const [selectedFamilyMemberId, setSelectedFamilyMemberId] = useState<string>('');
  const [vaultDocs, setVaultDocs] = useState<Array<{ id: string; document_type: string; original_filename: string; family_member_id: string | null }>>([]);
  const [selectedVaultDocIds, setSelectedVaultDocIds] = useState<Record<string, string>>({});

  useEffect(() => {
    const fetchInitialData = async () => {
      try {
        const [serviceRes, famRes, vaultRes] = await Promise.allSettled([
          api.get(`/services/${id}`),
          api.get('/family-members/'),
          api.get('/vault/documents'),
        ]);
        if (serviceRes.status === 'fulfilled') {
          setService(serviceRes.value.data);
        } else {
          setError(t('err.loadServiceDetails'));
        }
        if (famRes.status === 'fulfilled') {
          setFamilyMembers(famRes.value.data || []);
        }
        if (vaultRes.status === 'fulfilled') {
          setVaultDocs(vaultRes.value.data?.items || []);
        }
      } catch {
        setError(t('err.loadServiceDetails'));
      } finally {
        setIsLoading(false);
      }
    };
    if (id) fetchInitialData();
  }, [id]);

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <Loader2 className="animate-spin text-mono-text" size={32} />
      </div>
    );
  }

  if (error || !service) {
    return (
      <div className="bg-red-600/10 text-red-600 p-4 rounded-[16px] border border-red-600/20">
        {error || 'Service not found'}
      </div>
    );
  }

  const fetchCentres = async (draftId: string) => {
    const [centresRes, docsRes] = await Promise.all([
      api.get(`/services/${service.id}/centres`),
      api.get(`/requests/${draftId}/documents`)
    ]);
    const rawCentres: Centre[] = centresRes.data || [];
    const koovappallyCentres = rawCentres
      .filter((c: Centre) => 
        c.name.toLowerCase().includes('koovappally') || 
        c.name.toLowerCase().includes('kochi') || 
        c.code.includes('EKM')
      )
      .map((c: Centre) => ({
        ...c,
        name: c.name.replace(/Kochi\s*\(.*?\)/i, 'Koovappally').replace(/Kochi/i, 'Koovappally'),
        district: 'Kottayam'
      }));
    const finalCentres = koovappallyCentres.length > 0 ? koovappallyCentres : rawCentres.slice(0, 1).map(c => ({
      ...c,
      name: 'Akshaya Centre Koovappally',
      district: 'Kottayam'
    }));
    setCentres(finalCentres);
    if (finalCentres.length > 0) {
      setSelectedCentreId(finalCentres[0].id);
    }
    setDocuments(docsRes.data);
  };

  const handleCreateDraft = async () => {
    if (isProcessing) return;
    setIsProcessing(true);
    setError('');
    
    try {
      let draftId = requestId;
      
      if (!draftId) {
        const reqRes = await api.post('/requests/', {
          service_id: service.id,
          family_member_id: selectedFamilyMemberId || null,
        });
        draftId = reqRes.data.id;
        setRequestId(draftId);
      }
      
      const finalDraftId = draftId as string;
      setCurrentStep('centre');
      await fetchCentres(finalDraftId);
    } catch (err) {
      const e = err as AxiosError<{detail: string}>;
      setError(e.response?.data?.detail || 'Failed to initialize request. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSelectCentre = async () => {
    if (!requestId || !selectedCentreId || isProcessing) return;
    setIsProcessing(true);
    setError('');

    try {
      await api.post(`/requests/${requestId}/select-centre`, { centre_id: selectedCentreId });
      if (service.document_requirements.length > 0) {
        setCurrentStep('documents');
      } else {
        setCurrentStep('review');
      }
    } catch (err) {
      const e = err as AxiosError<{detail: string}>;
      setError(e.response?.data?.detail || 'Failed to assign centre. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleSubmit = async () => {
    if (!requestId || isProcessing) return;
    setIsProcessing(true);
    setError('');

    try {
      await api.post(`/requests/${requestId}/submit`);
      navigate(`/requests/${requestId}`);
    } catch (err) {
      const e = err as AxiosError<{detail: string}>;
      setError(e.response?.data?.detail || 'Failed to submit request. Please try again.');
      setIsProcessing(false);
    }
  };

  const requiredDocs = service.document_requirements.filter(req => req.requirement_type === 'REQUIRED');
  const allDocs = requiredDocs;

  const isRequirementSatisfied = (reqId: string) => {
    const hasUploaded = documents.some(d => d.requirement_id === reqId && d.status !== 'REJECTED');
    const hasStaged = !!stagedFiles[reqId];
    return hasUploaded || hasStaged;
  };

  const allRequirementsSatisfied = allDocs.length > 0 && allDocs.every(req => isRequirementSatisfied(req.id));

  const handleUploadAndContinue = async () => {
    if (!requestId || isProcessing) return;
    setIsProcessing(true);
    setError('');

    const newStatuses: Record<string, DocumentUploadStatus> = { ...docStatuses };
    const newErrors: Record<string, string> = { ...docErrors };
    let hasAnyFailure = false;

    for (const req of allDocs) {
      const staged = stagedFiles[req.id];
      if (!staged) continue;

      newStatuses[req.id] = 'uploading';
      delete newErrors[req.id];
      setDocStatuses({ ...newStatuses });
      setDocErrors({ ...newErrors });

      const formData = new FormData();
      formData.append('requirement_id', req.id);
      formData.append('file', staged);

      try {
        const res = await api.post(`/requests/${requestId}/documents`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        const uploadedDoc = res.data;
        setDocuments(prev => {
          const filtered = prev.filter(d => d.requirement_id !== uploadedDoc.requirement_id);
          return [...filtered, uploadedDoc];
        });
        newStatuses[req.id] = 'uploaded';
        setStagedFiles(prev => {
          const updated = { ...prev };
          delete updated[req.id];
          return updated;
        });
      } catch (err) {
        hasAnyFailure = true;
        newStatuses[req.id] = 'failed';
        const e = err as AxiosError<{ detail: string }>;
        newErrors[req.id] = e.response?.data?.detail || 'Upload failed.';
      }

      setDocStatuses({ ...newStatuses });
      setDocErrors({ ...newErrors });
    }

    setIsProcessing(false);

    if (!hasAnyFailure) {
      setCurrentStep('review');
    }
  };

  return (
    <div className="max-w-4xl mx-auto pb-12">
      <button 
        onClick={() => navigate(`/services/${service.id}`)}
        className="flex items-center gap-2 text-sm font-medium text-mono-muted hover:text-mono-text mb-8 transition-colors"
      >
        <ArrowLeft size={16} />
        Cancel & Return to Service
      </button>

      <div className="mb-8">
        <h1 className="text-2xl font-bold text-mono-text mb-2">{t('citizen.newRequestTitle')}</h1>
        <p className="text-mono-muted">{service.name}</p>
      </div>

      <div className="flex items-center justify-between mb-12 px-2 sm:px-8">
        {[
          { id: 'requirements', label: 'Requirements', visible: true, stepNumber: 1 },
          { id: 'centre', label: 'Centre', visible: true, stepNumber: 2 },
          { id: 'documents', label: 'Documents', visible: service.document_requirements.length > 0, stepNumber: 3 },
          { id: 'review', label: 'Review', visible: true, stepNumber: service.document_requirements.length > 0 ? 4 : 3 }
        ].filter(s => s.visible).map((step, index, arr) => {
          const stepIndex = arr.findIndex(s => s.id === step.id);
          const currentIndex = arr.findIndex(s => s.id === currentStep);
          const isPast = currentIndex > stepIndex;
          const isCurrent = currentStep === step.id;
          
          return (
            <div key={step.id} className="flex items-center flex-1 last:flex-none">
              <div className="relative flex flex-col items-center shrink-0">
                <div className={clsx(
                  "w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm transition-colors z-10",
                  isPast || isCurrent ? "bg-mono-text text-white" : "bg-ink-200 text-mono-muted"
                )}>
                  {isPast ? <CheckCircle2 size={20} /> : step.stepNumber}
                </div>
                <span className={clsx("absolute top-12 text-xs font-semibold uppercase tracking-wider whitespace-nowrap", 
                  (isPast || isCurrent) ? "text-mono-text" : "text-mono-muted"
                )}>
                  {step.label}
                </span>
              </div>
              
              {index < arr.length - 1 && (
                <div className={clsx(
                  "flex-1 h-[2px] mx-2 sm:mx-4 transition-colors",
                  currentIndex > stepIndex ? "bg-mono-text" : "bg-ink-200"
                )}></div>
              )}
            </div>
          );
        })}
      </div>

      {error && (
        <div className="bg-red-600/10 text-red-600 p-4 rounded-[16px] mb-6 border border-red-600/20 text-sm">
          {error}
        </div>
      )}

      <div className="bg-mono-surface rounded-[16px] border border-mono-border overflow-hidden">
        
        {currentStep === 'requirements' && (
          <div className="p-8">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-mono-muted/20">
              <div className="w-12 h-12 bg-blue-600/10 rounded-[16px] flex items-center justify-center text-mono-text">
                <FileCheck size={24} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-mono-text">{t('citizen.reviewRequirements')}</h2>
                <p className="text-sm text-mono-muted">{t('citizen.ensureMandatoryDocs')}</p>
              </div>
            </div>

            <div className="space-y-8">
              <div className="bg-mono-surface p-4 rounded-xl border border-mono-border">
                <label className="block text-[11px] font-bold text-mono-muted uppercase tracking-wider mb-2">
                  {tVisit('family.selectApplicant')}
                </label>
                <select
                  value={selectedFamilyMemberId}
                  onChange={(e) => setSelectedFamilyMemberId(e.target.value)}
                  className="w-full rounded-xl border border-mono-border bg-white px-3 py-2 text-sm"
                >
                  <option value="">{tVisit('family.selfApplicant')}</option>
                  {familyMembers.map((fm) => (
                    <option key={fm.id} value={fm.id}>
                      {fm.full_name} ({fm.relationship})
                    </option>
                  ))}
                </select>
              </div>

              {requiredDocs.length > 0 && (
                <div>
                  <h3 className="text-[11px] font-bold text-mono-muted mb-4 uppercase tracking-wider">{t('citizen.requiredDocuments')}</h3>
                  <ul className="space-y-3">
                    {requiredDocs.map(req => (
                      <li key={req.id} className="flex items-start gap-3 bg-mono-surface p-4 rounded-xl border border-mono-border">
                        <CheckCircle2 size={18} className="text-mono-text mt-0.5 shrink-0" />
                        <div>
                          <p className="font-medium text-mono-text text-sm flex items-center gap-2">
                            {req.name}
                            <span className="text-red-600 text-[10px] font-bold uppercase tracking-wider px-1.5 py-0.5 bg-red-50 rounded">{t('citizen.required')}</span>
                          </p>
                          {req.description && (
                            <p className="text-xs text-mono-muted mt-1">{req.description}</p>
                          )}
                        </div>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {requiredDocs.length === 0 && (
                <p className="text-mono-muted text-sm">{t('citizen.noMandatoryDocs')}</p>
              )}
            </div>

            <div className="mt-8 flex justify-end">
              <button
                onClick={handleCreateDraft}
                disabled={isProcessing}
                className="flex items-center gap-2 bg-mono-text hover:bg-mono-text disabled:opacity-70 text-white font-semibold px-6 py-2.5 rounded-[16px] transition-all "
              >
                {isProcessing && <Loader2 size={18} className="animate-spin" />}
                Acknowledge & Continue
                <ChevronRight size={18} />
              </button>
            </div>
          </div>
        )}

        {currentStep === 'centre' && (
          <div className="p-8">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-mono-muted/20">
              <div className="w-12 h-12 bg-blue-600/10 rounded-[16px] flex items-center justify-center text-mono-text">
                <Building2 size={24} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-mono-text">{t('citizen.selectAkshayaCentre')}</h2>
                <p className="text-sm text-mono-muted">{t('citizen.chooseSupportingCentre')}</p>
              </div>
            </div>

            <div className="space-y-3">
              {centres.map((centre) => (
                <label 
                  key={centre.id} 
                  className={clsx(
                    "flex items-start gap-4 p-5 rounded-2xl border-2 cursor-pointer transition-all",
                    selectedCentreId === centre.id 
                      ? "border-mono-text bg-mono-surface/50 shadow-sm" 
                      : "border-mono-border hover:border-mono-muted bg-mono-bg"
                  )}
                >
                  <div className="pt-1">
                    <div className={clsx(
                      "w-5 h-5 rounded-full border-2 flex items-center justify-center",
                      selectedCentreId === centre.id ? "border-mono-text" : "border-mono-muted"
                    )}>
                      {selectedCentreId === centre.id && <div className="w-2.5 h-2.5 rounded-full bg-mono-text" />}
                    </div>
                  </div>
                  <input 
                    type="radio" 
                    name="centre" 
                    value={centre.id} 
                    checked={selectedCentreId === centre.id}
                    onChange={() => setSelectedCentreId(centre.id)}
                    className="sr-only"
                  />
                  <div className="flex-1">
                    <div className="flex justify-between items-start">
                      <h3 className="font-bold text-mono-text text-[15px]">{centre.name}</h3>
                      <span className="text-xs bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold px-2.5 py-0.5 rounded-full whitespace-nowrap ml-2">
                        Official Centre
                      </span>
                    </div>
                    <p className="text-sm text-mono-muted mt-1">{centre.district} • {centre.code}</p>
                    <p className="text-xs text-mono-muted mt-0.5">{t('citizen.assignedCentreHelp')}</p>
                  </div>
                </label>
              ))}
            </div>

            <div className="mt-8 flex justify-between">
              <button
                onClick={() => setCurrentStep('requirements')}
                disabled={isProcessing}
                className="text-mono-muted font-medium px-4 py-2 hover:bg-mono-bg rounded-[16px] transition-colors"
              >
                Back
              </button>
              <button
                onClick={handleSelectCentre}
                disabled={!selectedCentreId || isProcessing}
                className="flex items-center gap-2 bg-mono-text hover:bg-mono-text disabled:bg-ink-300 disabled:cursor-not-allowed text-white font-semibold px-6 py-2.5 rounded-[16px] transition-all "
              >
                {isProcessing && <Loader2 size={18} className="animate-spin" />}
                Confirm Centre
                <ChevronRight size={18} />
              </button>
            </div>
          </div>
        )}

        {currentStep === 'documents' && (
          <div className="p-8">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-mono-muted/20">
              <div className="w-12 h-12 bg-blue-600/10 rounded-[16px] flex items-center justify-center text-mono-text">
                <UploadCloud size={24} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-mono-text">{t('citizen.uploadDocuments')}</h2>
                <p className="text-sm text-mono-muted">{t('citizen.provideRequiredDocs')}</p>
              </div>
            </div>

            <div className="space-y-4">
              {allDocs.map(req => {
                const existingDoc = documents.find(d => d.requirement_id === req.id);
                const staged = stagedFiles[req.id];
                const status = docStatuses[req.id];
                const errorMsg = docErrors[req.id];

                return (
                  <div key={req.id} className="space-y-2">
                    <DocumentUpload
                      requestId={requestId!}
                      requirement={req}
                      existingDocument={existingDoc}
                      stagedFile={staged}
                      uploadStatus={status}
                      uploadErrorMessage={errorMsg}
                      disabled={isProcessing}
                      onSelectFile={(selectedFile) => {
                        setStagedFiles(prev => ({ ...prev, [req.id]: selectedFile }));
                        setDocStatuses(prev => {
                          const updated = { ...prev };
                          delete updated[req.id];
                          return updated;
                        });
                        setDocErrors(prev => {
                          const updated = { ...prev };
                          delete updated[req.id];
                          return updated;
                        });
                      }}
                      onRemoveStagedFile={() => {
                        setStagedFiles(prev => {
                          const updated = { ...prev };
                          delete updated[req.id];
                          return updated;
                        });
                        setDocStatuses(prev => {
                          const updated = { ...prev };
                          delete updated[req.id];
                          return updated;
                        });
                        setDocErrors(prev => {
                          const updated = { ...prev };
                          delete updated[req.id];
                          return updated;
                        });
                      }}
                    />
                    {vaultDocs.length > 0 && requestId && (
                      <div className="flex flex-col sm:flex-row gap-2 pl-2">
                        <select
                          value={selectedVaultDocIds[req.id] || ''}
                          onChange={(e) => setSelectedVaultDocIds(prev => ({ ...prev, [req.id]: e.target.value }))}
                          className="rounded-xl border border-mono-border bg-white px-3 py-1.5 text-xs flex-1"
                        >
                          <option value="">{t('citizen.chooseFromVault')}</option>
                          {vaultDocs.map((vd) => (
                            <option key={vd.id} value={vd.id}>
                              {vd.document_type} — {vd.original_filename}
                            </option>
                          ))}
                        </select>
                        <button
                          type="button"
                          disabled={!selectedVaultDocIds[req.id] || isProcessing}
                          onClick={async () => {
                            const vdId = selectedVaultDocIds[req.id];
                            if (!vdId || !requestId) return;
                            setIsProcessing(true);
                            try {
                              await api.post(`/requests/${requestId}/documents/attach-from-vault`, {
                                requirement_id: req.id,
                                vault_document_id: vdId,
                              });
                              const docsRes = await api.get(`/requests/${requestId}/documents`);
                              setDocuments(docsRes.data || []);
                            } catch (err: any) {
                              setDocErrors(prev => ({ ...prev, [req.id]: err?.response?.data?.detail || 'Failed to attach from vault' }));
                            } finally {
                              setIsProcessing(false);
                            }
                          }}
                          className="px-3 py-1.5 rounded-xl bg-mono-text text-mono-bg text-xs font-semibold disabled:opacity-50"
                        >
                          {tVisit('vault.attachFromVault')}
                        </button>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>

            <div className="mt-8 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <button
                type="button"
                onClick={() => setCurrentStep('centre')}
                disabled={isProcessing}
                className="text-mono-muted font-medium px-4 py-2 hover:bg-mono-bg rounded-[16px] transition-colors order-2 sm:order-1 self-start sm:self-auto"
              >
                Back
              </button>

              <div className="flex flex-col items-end gap-1.5 order-1 sm:order-2">
                <button
                  type="button"
                  onClick={handleUploadAndContinue}
                  disabled={!allRequirementsSatisfied || isProcessing}
                  className="flex items-center gap-2 bg-mono-text hover:bg-black disabled:bg-ink-300 disabled:cursor-not-allowed text-white font-semibold px-6 py-2.5 rounded-[16px] transition-all"
                >
                  {isProcessing && <Loader2 size={18} className="animate-spin" />}
                  {isProcessing ? 'Uploading...' : 'Upload and continue'}
                  {!isProcessing && <ChevronRight size={18} />}
                </button>
                {!allRequirementsSatisfied && (
                  <span className="text-xs text-mono-muted font-medium">
                    Select all documents to continue
                  </span>
                )}
              </div>
            </div>
          </div>
        )}


        {currentStep === 'review' && (
          <div className="p-8">
            <div className="flex items-center gap-3 mb-6 pb-6 border-b border-mono-muted/20">
              <div className="w-12 h-12 bg-blue-600/10 rounded-[16px] flex items-center justify-center text-mono-text">
                <Send size={24} />
              </div>
              <div>
                <h2 className="text-xl font-bold text-mono-text">{t('citizen.reviewSubmit')}</h2>
                <p className="text-sm text-mono-muted">{t('citizen.verifyBeforeSubmit')}</p>
              </div>
            </div>

            <div className="bg-mono-bg p-6 rounded-[16px] border border-mono-muted/20 space-y-4 mb-8">
              <div>
                <div className="text-xs font-semibold text-mono-muted uppercase tracking-wider mb-1">{t('common.service')}</div>
                <div className="font-medium text-mono-text">{service.name}</div>
              </div>
              
              <div>
                <div className="text-xs font-semibold text-mono-muted uppercase tracking-wider mb-1">{t('citizen.baseFee')}</div>
                <div className="font-medium text-mono-text">{formatFee(service.base_fee)}</div>
              </div>

              {selectedCentreId && (
                <div>
                  <div className="text-xs font-semibold text-mono-muted uppercase tracking-wider mb-1">{t('citizen.selectedCentre')}</div>
                  <div className="font-medium text-mono-text">
                    {centres.find(c => c.id === selectedCentreId)?.name}
                  </div>
                </div>
              )}

              {documents.length > 0 && (
                <div>
                  <div className="text-xs font-semibold text-mono-muted uppercase tracking-wider mb-2 mt-4">{t('citizen.uploadedDocs')}</div>
                  <div className="space-y-3 bg-mono-surface p-4 rounded-xl border border-mono-border">
                    {documents.map(doc => {
                      const req = service.document_requirements.find(r => r.id === doc.requirement_id);
                      return (
                        <div key={doc.id} className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-sm text-mono-text border-b last:border-0 border-mono-border pb-3 last:pb-0">
                          <div className="flex items-start gap-2">
                            <CheckCircle2 size={16} className="text-green-600 shrink-0 mt-0.5" />
                            <div className="flex flex-col">
                              <span className="font-semibold">{req?.name}</span>
                              <span className="text-mono-muted text-[13px]">{doc.original_filename}</span>
                              <span className="text-xs text-mono-muted mt-0.5">{(doc.size_bytes / 1024 / 1024).toFixed(1)} MB</span>
                            </div>
                          </div>
                          <div className="flex items-center gap-3 ml-6 sm:ml-0">
                            <a 
                              href={`${api.defaults.baseURL}/requests/${requestId}/documents/${doc.id}/download`}
                              target="_blank"
                              rel="noreferrer"
                              className="text-xs font-semibold text-mono-text hover:underline"
                            >
                              View Document
                            </a>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>

            <div className="bg-accent-50 text-blue-800 p-4 rounded-[16px] text-sm mb-8">
              By submitting this request, you agree to provide all mandatory documents to the Akshaya Centre for processing.
            </div>

            <div className="flex justify-between items-center">
              <button
                onClick={() => {
                  if (service.document_requirements.length > 0) setCurrentStep('documents');
                  else setCurrentStep('centre');
                }}
                disabled={isProcessing}
                className="text-mono-muted font-medium px-4 py-2 hover:bg-mono-bg rounded-[16px] transition-colors"
              >
                Back
              </button>
              <button
                onClick={handleSubmit}
                disabled={isProcessing}
                className="flex items-center gap-2 bg-mono-text hover:bg-mono-text disabled:opacity-70 text-white font-semibold px-8 py-3 rounded-[16px] transition-all transform hover:-translate-y-0.5"
              >
                {isProcessing ? <Loader2 size={20} className="animate-spin" /> : <Send size={20} />}
                Submit Request
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
