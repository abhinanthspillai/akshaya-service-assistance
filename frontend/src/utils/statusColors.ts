export const STATUS_COLOR_MAP: Record<string, string> = {
  DRAFT: 'bg-slate-100 text-slate-700 border-slate-200',
  SUBMITTED: 'bg-sky-50 text-sky-700 border-sky-200',
  WAITING_FOR_CENTRE: 'bg-amber-50 text-amber-800 border-amber-200',
  ACCEPTED: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  UNDER_REVIEW: 'bg-blue-50 text-blue-700 border-blue-200',
  CORRECTION_REQUIRED: 'bg-orange-50 text-orange-800 border-orange-200',
  INTERACTION_REQUIRED: 'bg-purple-50 text-purple-800 border-purple-200',
  INTERACTION_SCHEDULED: 'bg-violet-50 text-violet-800 border-violet-200',
  READY_FOR_PROCESSING: 'bg-cyan-50 text-cyan-800 border-cyan-200',
  PROCESSING: 'bg-teal-50 text-teal-800 border-teal-200',
  PAYMENT_PENDING: 'bg-yellow-50 text-yellow-800 border-yellow-200',
  COMPLETED: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  CLOSED: 'bg-green-50 text-green-800 border-green-200',
  CANCELLED: 'bg-rose-50 text-rose-700 border-rose-200',
  UNABLE_TO_PROCEED: 'bg-red-50 text-red-800 border-red-200',
};

export function getStatusColorClass(status: string): string {
  return STATUS_COLOR_MAP[status] || 'bg-slate-100 text-slate-700 border-slate-200';
}
