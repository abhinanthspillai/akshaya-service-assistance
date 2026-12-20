export type SupportedLang = 'en' | 'ml';

export const VISIT_SLOT_TRANSLATIONS: Record<string, { en: string; ml: string }> = {
  'visit.allotTitle': {
    en: 'Allot Visit Slot',
    ml: 'സന്ദർശന സമയം അനുവദിക്കുക',
  },
  'visit.date': {
    en: 'Visit Date',
    ml: 'സന്ദർശന തീയതി',
  },
  'visit.startTime': {
    en: 'Start Time',
    ml: 'ആരംഭ സമയം',
  },
  'visit.attendingStaff': {
    en: 'Attending Staff',
    ml: 'പരിശോധിക്കുന്ന ഉദ്യോഗസ്ഥൻ',
  },
  'visit.allotButton': {
    en: 'Allot Slot',
    ml: 'സമയം അനുവദിക്കുക',
  },
  'visit.awaitingAllotment': {
    en: 'Awaiting centre staff to allot your visit slot.',
    ml: 'സന്ദർശന സമയം അനുവദിക്കുന്നതിനായി അക്ഷയ കേന്ദ്രത്തിലെ ഉദ്യോഗസ്ഥരെ കാത്തിരിക്കുന്നു.',
  },
  'visit.attendingStaffLabel': {
    en: 'Attending Staff',
    ml: 'പരിശോധിക്കുന്ന ഉദ്യോഗസ്ഥൻ',
  },
  'visit.postponementsUsed': {
    en: 'Postponements used',
    ml: 'മാറ്റിവച്ച തവണകൾ',
  },
  'visit.postponeLimitReached': {
    en: 'Maximum of 3 postponements reached. A missed visit requires Centre Manager review.',
    ml: 'പരമാവധി 3 തവണ മാറ്റിവച്ചു. ഇനി മാറ്റിവയ്ക്കാൻ കഴിയില്ല.',
  },
  'visit.postponeButton': {
    en: 'Postpone Visit',
    ml: 'സന്ദർശനം മാറ്റിവയ്ക്കുക',
  },
  'visit.postponeReasonPlaceholder': {
    en: 'Reason for postponement (optional)',
    ml: 'മാറ്റിവയ്ക്കാനുള്ള കാരണം (ഐച്ഛികം)',
  },
  'visit.settingsTitle': {
    en: 'Visit Slot Settings',
    ml: 'സന്ദർശന സമയ ക്രമീകരണങ്ങൾ',
  },
  'visit.slotLengthMinutes': {
    en: 'Slot Length (mins)',
    ml: 'സ്ലോട്ട് ദൈർഘ്യം (മിനിറ്റ്)',
  },
  'visit.saveSettings': {
    en: 'Save Settings',
    ml: 'ക്രമീകരണങ്ങൾ സേവ് ചെയ്യുക',
  },
};

export function tVisit(key: string, lang: SupportedLang = 'en'): string {
  return VISIT_SLOT_TRANSLATIONS[key]?.[lang] ?? key;
}
