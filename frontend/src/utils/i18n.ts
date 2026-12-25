export type SupportedLang = 'en' | 'ml';

export const TRANSLATIONS: Record<string, { en: string; ml: string }> = {
  // Navigation
  'nav.dashboard': { en: 'Dashboard', ml: 'ഡാഷ്‌ബോർഡ്' },
  'nav.myRequests': { en: 'My Requests', ml: 'എന്റെ അപേക്ഷകൾ' },
  'nav.services': { en: 'Services', ml: 'സേവനങ്ങൾ' },
  'nav.schemes': { en: 'Schemes', ml: 'പദ്ധതികൾ' },
  'nav.familyVault': { en: 'Family & Vault', ml: 'കുടുംബവും വോൾട്ടും' },
  'nav.notifications': { en: 'Notifications', ml: 'അറിയിപ്പുകൾ' },
  'nav.support': { en: 'Help & Support', ml: 'സഹായവും പിന്തുണയും' },
  'nav.supportTickets': { en: 'Support Tickets', ml: 'സപ്പോർട്ട് ടിക്കറ്റുകൾ' },
  'nav.requests': { en: 'Requests', ml: 'അപേക്ഷകൾ' },
  'nav.queue': { en: 'Work Queue', ml: 'വർക്ക് ക്യൂ' },
  'nav.employees': { en: 'Employees', ml: 'ജീവനക്കാർ' },
  'nav.escalations': { en: 'Escalations', ml: 'എസ്കലേഷനുകൾ' },
  'nav.auditLogs': { en: 'Audit Logs', ml: 'ഓഡിറ്റ് ലോഗുകൾ' },
  'nav.centres': { en: 'Centres & Staff', ml: 'കേന്ദ്രങ്ങളും ജീവനക്കാരും' },
  'nav.serviceCatalogue': { en: 'Service Catalogue', ml: 'സേവന കാറ്റലോഗ്' },
  'nav.schemesRules': { en: 'Schemes & Rules', ml: 'പദ്ധതികളും നിയമങ്ങളും' },
  'nav.logout': { en: 'Logout', ml: 'ലോഗൗട്ട്' },
  'nav.languageToggle': { en: 'മലയാളം', ml: 'English' },

  // Common
  'common.search': { en: 'Search', ml: 'തിരയുക' },
  'common.save': { en: 'Save', ml: 'സേവ് ചെയ്യുക' },
  'common.cancel': { en: 'Cancel', ml: 'റദ്ദാക്കുക' },
  'common.back': { en: 'Back', ml: 'തിരികെ' },
  'common.submit': { en: 'Submit', ml: 'സമർപ്പിക്കുക' },
  'common.loading': { en: 'Loading...', ml: 'ലോഡ് ചെയ്യുന്നു...' },

  // Visit slots (Stage 1)
  'visit.allotTitle': { en: 'Allot Visit Slot', ml: 'സന്ദർശന സമയം അനുവദിക്കുക' },
  'visit.date': { en: 'Visit Date', ml: 'സന്ദർശന തീയതി' },
  'visit.startTime': { en: 'Start Time', ml: 'ആരംഭ സമയം' },
  'visit.attendingStaff': { en: 'Attending Staff', ml: 'പരിശോധിക്കുന്ന ഉദ്യോഗസ്ഥൻ' },
  'visit.allotButton': { en: 'Allot Slot', ml: 'സമയം അനുവദിക്കുക' },
  'visit.awaitingAllotment': {
    en: 'Awaiting centre staff to allot your visit slot.',
    ml: 'സന്ദർശന സമയം അനുവദിക്കുന്നതിനായി അക്ഷയ കേന്ദ്രത്തിലെ ഉദ്യോഗസ്ഥരെ കാത്തിരിക്കുന്നു.',
  },
  'visit.attendingStaffLabel': { en: 'Attending Staff', ml: 'പരിശോധിക്കുന്ന ഉദ്യോഗസ്ഥൻ' },
  'visit.postponementsUsed': { en: 'Postponements used', ml: 'മാറ്റിവച്ച തവണകൾ' },
  'visit.postponeLimitReached': {
    en: 'Maximum of 3 postponements reached. A missed visit requires Centre Manager review.',
    ml: 'പരമാവധി 3 തവണ മാറ്റിവച്ചു. ഇനി മാറ്റിവയ്ക്കാൻ കഴിയില്ല.',
  },
  'visit.postponeButton': { en: 'Postpone Visit', ml: 'സന്ദർശനം മാറ്റിവയ്ക്കുക' },
  'visit.postponeReasonPlaceholder': {
    en: 'Reason for postponement (optional)',
    ml: 'മാറ്റിവയ്ക്കാനുള്ള കാരണം (ഐച്ഛികം)',
  },
  'visit.settingsTitle': { en: 'Visit Slot Settings', ml: 'സന്ദർശന സമയ ക്രമീകരണങ്ങൾ' },
  'visit.slotLengthMinutes': { en: 'Slot Length (mins)', ml: 'സ്ലോട്ട് ദൈർഘ്യം (മിനിറ്റ്)' },
  'visit.saveSettings': { en: 'Save Settings', ml: 'ക്രമീകരണങ്ങൾ സേവ് ചെയ്യുക' },

  // Family & Vault (Stage 2)
  'family.title': { en: 'Family Profiles', ml: 'കുടുംബാംഗങ്ങളുടെ പ്രൊഫൈലുകൾ' },
  'family.addMember': { en: 'Add Family Member', ml: 'കുടുംബാംഗത്തെ ചേർക്കുക' },
  'family.selectApplicant': { en: 'Select Applicant', ml: 'അപേക്ഷകനെ തിരഞ്ഞെടുക്കുക' },
  'family.selfApplicant': { en: 'Myself (Account Holder)', ml: 'ഞാൻ തന്നെ' },
  'vault.title': { en: 'Private Document Vault', ml: 'സ്വകാര്യ ഡോക്യുമെന്റ് വോൾട്ട്' },
  'vault.privateNotice': {
    en: 'Private to you. Akshaya staff can only see copies you explicitly attach to a request.',
    ml: 'നിങ്ങൾക്ക് മാത്രം കാണാവുന്നത്. അപേക്ഷയോടൊപ്പം ചേർക്കുന്ന പകർപ്പുകൾ മാത്രമേ സ്റ്റാഫിന് കാണാൻ കഴിയൂ.',
  },
  'vault.uploadDocument': { en: 'Upload to Vault', ml: 'വോൾട്ടിലേക്ക് അപ്‌ലോഡ് ചെയ്യുക' },
  'vault.attachFromVault': { en: 'Attach from Vault', ml: 'വോൾട്ടിൽ നിന്ന് ചേർക്കുക' },

  // Schemes & Eligibility (Stage 3)
  'schemes.title': {
    en: 'Scheme Directory & Eligibility',
    ml: 'പദ്ധതി ഡയറക്ടറിയും യോഗ്യതാ പരിശോധനയും',
  },
  'schemes.guidanceOnly': {
    en: 'Guidance only — this check never blocks submitting a service request.',
    ml: 'മാർഗ്ഗനിർദ്ദേശം മാത്രം — ഇത് അപേക്ഷ സമർപ്പിക്കുന്നതിനെ തടയില്ല.',
  },
  'schemes.checkEligibility': { en: 'Check Eligibility', ml: 'യോഗ്യത പരിശോധിക്കുക' },
  'schemes.lastVerified': { en: 'Last verified', ml: 'അവസാനം പരിശോധിച്ചത്' },
  'schemes.officialSource': { en: 'Official Source', ml: 'ഔദ്യോഗിക ഉറവിടം' },
  'schemes.demoBadge': { en: 'Demo Data', ml: 'ഡെമോ ഡാറ്റ' },

  // Public Tracking & Verification (Stage 4)
  'public.trackTitle': { en: 'Track Your Request', ml: 'നിങ്ങളുടെ അപേക്ഷ ട്രാക്ക് ചെയ്യുക' },
  'public.trackPlaceholder': {
    en: 'Enter tracking code (e.g. SHY-...)',
    ml: 'ട്രാക്കിംഗ് കോഡ് നൽകുക',
  },
  'public.verifyTitle': {
    en: 'Verify SAHAYA Certificate',
    ml: 'സഹായ സർട്ടിഫിക്കറ്റ് പരിശോധിക്കുക',
  },
  'public.verifyDisclaimer': {
    en: 'This confirms the file was issued through SAHAYA and does not replace official government verification.',
    ml: 'ഈ ഫയൽ സഹായ വഴി നൽകിയതാണെന്ന് ഇത് സ്ഥിരീകരിക്കുന്നു; ഇത് ഔദ്യോഗിക സർക്കാർ പരിശോധനയ്ക്ക് പകരമല്ല.',
  },

  // Ratings & Scorecards (Stage 5)
  'rating.title': { en: 'Rate This Service', ml: 'ഈ സേവനം വിലയിരുത്തുക' },
  'rating.submit': { en: 'Submit Rating', ml: 'റേറ്റിംഗ് സമർപ്പിക്കുക' },
  'scorecard.title': { en: 'Centre Scorecard', ml: 'കേന്ദ്രത്തിന്റെ സ്കോർകാർഡ്' },
  'scorecard.notEnoughData': {
    en: 'Not enough data yet (minimum 5 completed requests required).',
    ml: 'മതിയായ ഡാറ്റ ഇതുവരെ ലഭ്യമല്ല.',
  },

  // Landing Page
  'landing.home': { en: 'Home', ml: 'ഹോം' },
  'landing.services': { en: 'Services', ml: 'സേവനങ്ങൾ' },
  'landing.howItWorks': { en: 'How it works', ml: 'പ്രവർത്തനരീതി' },
  'landing.about': { en: 'About', ml: 'ഞങ്ങളെക്കുറിച്ച്' },
  'landing.track': { en: 'Track Request', ml: 'അപേക്ഷ ട്രാക്ക് ചെയ്യുക' },
  'landing.verify': { en: 'Verify Certificate', ml: 'സർട്ടിഫിക്കറ്റ് പരിശോധിക്കുക' },
  'landing.register': { en: 'Register', ml: 'രജിസ്റ്റർ ചെയ്യുക' },
  'landing.login': { en: 'Login', ml: 'ലോഗിൻ' },

  // About Page
  'about.badge': { en: 'About SAHAYA & Akshaya', ml: 'സഹായയും അക്ഷയയും' },
  'about.heading': {
    en: 'Simplifying Civic & Government Services for Every Citizen',
    ml: 'ഓരോ പൗരനും സർക്കാർ സേവനങ്ങൾ ലളിതമാക്കുന്നു',
  },
  'about.intro': {
    en: 'SAHAYA is a unified digital service facilitation platform created to connect citizens directly with certified Akshaya Centres across Kerala, streamlining public service requests, document verification, and status monitoring.',
    ml: 'കേരളത്തിലെ അംഗീകൃത അക്ഷയ കേന്ദ്രങ്ങളുമായി പൗരന്മാരെ നേരിട്ട് ബന്ധിപ്പിക്കുന്ന ഏകീകൃത ഡിജിറ്റൽ സേവന പ്ലാറ്റ്‌ഫോമാണ് സഹായ.',
  },
  'about.pillar1Title': { en: 'Official Akshaya Network', ml: 'ഔദ്യോഗിക അക്ഷയ ശൃംഖല' },
  'about.pillar2Title': { en: 'Secure & Private', ml: 'സുരക്ഷിതവും സ്വകാര്യവും' },
  'about.pillar3Title': { en: 'Real-time Tracking', ml: 'തത്സമയ ട്രാക്കിംഗ്' },
  'about.missionTitle': { en: 'Our Mission', ml: 'ഞങ്ങളുടെ ലക്ഷ്യം' },

  // Auth
  'auth.loginTitle': { en: 'Sign in to SAHAYA', ml: 'സഹായയിൽ സൈൻ ഇൻ ചെയ്യുക' },
  'auth.registerTitle': { en: 'Create Citizen Account', ml: 'പൗരൻ അക്കൗണ്ട് തുറക്കുക' },
  'auth.forgotPassword': { en: 'Forgot Password?', ml: 'പാസ്‌വേഡ് മറന്നോ?' },

  // Status labels
  'status.DRAFT': { en: 'Draft', ml: 'കരട്' },
  'status.SUBMITTED': { en: 'Submitted', ml: 'സമർപ്പിച്ചു' },
  'status.WAITING_FOR_CENTRE': {
    en: 'Waiting for Akshaya Centre',
    ml: 'അക്ഷയ കേന്ദ്രത്തിന്റെ അനുമതിക്കായി കാത്തിരിക്കുന്നു',
  },
  'status.ACCEPTED': { en: 'Accepted', ml: 'സ്വീകരിച്ചു' },
  'status.UNDER_REVIEW': { en: 'Under Review', ml: 'പരിശോധനയിലാണ്' },
  'status.CORRECTION_REQUIRED': { en: 'Correction Required', ml: 'തിരുത്തൽ ആവശ്യമാണ്' },
  'status.INTERACTION_REQUIRED': { en: 'Interaction Required', ml: 'നേരിട്ടുള്ള സന്ദർശനം ആവശ്യമാണ്' },
  'status.INTERACTION_SCHEDULED': { en: 'Interaction Scheduled', ml: 'സന്ദർശനം നിശ്ചയിച്ചു' },
  'status.READY_FOR_PROCESSING': { en: 'Ready for Processing', ml: 'പ്രോസസ്സിംഗിന് തയ്യാർ' },
  'status.PROCESSING': { en: 'Processing', ml: 'പ്രോസസ്സ് ചെയ്യുന്നു' },
  'status.PAYMENT_PENDING': { en: 'Payment Pending', ml: 'പേയ്‌മെന്റ് ബാക്കിയുണ്ട്' },
  'status.COMPLETED': { en: 'Completed', ml: 'പൂർത്തിയായി' },
  'status.CLOSED': { en: 'Closed', ml: 'അടച്ചു' },
  'status.CANCELLED': { en: 'Cancelled', ml: 'റദ്ദാക്കി' },
  'status.UNABLE_TO_PROCEED': { en: 'Unable to Proceed', ml: 'മുന്നോട്ട് പോകാൻ കഴിയില്ല' },
};

export const VISIT_SLOT_TRANSLATIONS = TRANSLATIONS;

export function t(key: string, lang: SupportedLang = 'en'): string {
  return TRANSLATIONS[key]?.[lang] ?? key;
}

export function tVisit(key: string, lang: SupportedLang = 'en'): string {
  return t(key, lang);
}
