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

  // Common UI additions
  'common.retry': { en: 'Retry', ml: 'വീണ്ടും ശ്രമിക്കുക' },
  'common.refresh': { en: 'Refresh', ml: 'പുതുക്കുക' },
  'common.yes': { en: 'Yes', ml: 'അതെ' },
  'common.no': { en: 'No', ml: 'അല്ല' },
  'common.actions': { en: 'Actions', ml: 'നടപടികൾ' },
  'common.action': { en: 'Action', ml: 'നടപടി' },
  'common.status': { en: 'Status', ml: 'നില' },
  'common.service': { en: 'Service', ml: 'സേവനം' },
  'common.close': { en: 'Close', ml: 'അടയ്ക്കുക' },
  'common.optional': { en: '(Optional)', ml: '(ഓപ്ഷണൽ)' },
  'common.verified': { en: 'Verified', ml: 'പരിശോധിച്ചത്' },
  'common.system': { en: 'System', ml: 'സിസ്റ്റം' },
  'common.none': { en: 'None', ml: 'ഒന്നുമില്ല' },
  'common.selectEllipsis': { en: 'Select...', ml: 'തിരഞ്ഞെടുക്കുക...' },
  'common.of': { en: 'of', ml: 'ൽ' },
  'common.id': { en: 'ID', ml: 'ഐഡി' },

  // Error & validation messages
  'err.backendUnavailable': {
    en: 'Backend is unavailable. Please try again later.',
    ml: 'ബാക്കെൻഡ് ലഭ്യമല്ല. ദയവായി പിന്നീട് വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.invalidCredentials': {
    en: 'Invalid email or password',
    ml: 'തെറ്റായ ഇമെയിൽ അല്ലെങ്കിൽ പാസ്‌വേഡ്',
  },
  'err.unexpected': {
    en: 'An unexpected error occurred.',
    ml: 'അപ്രതീക്ഷിതമായ ഒരു പിശക് സംഭവിച്ചു.',
  },
  'err.passwordsMismatch': {
    en: 'Passwords do not match',
    ml: 'പാസ്‌വേഡുകൾ പൊരുത്തപ്പെടുന്നില്ല',
  },
  'err.passwordsMismatchRecheck': {
    en: 'Passwords do not match. Please re-check.',
    ml: 'പാസ്‌വേഡുകൾ പൊരുത്തപ്പെടുന്നില്ല. ദയവായി വീണ്ടും പരിശോധിക്കുക.',
  },
  'err.passwordMin6': {
    en: 'Password must be at least 6 characters long.',
    ml: 'പാസ്‌വേഡ് കുറഞ്ഞത് 6 അക്ഷരങ്ങളെങ്കിലും ഉണ്ടായിരിക്കണം.',
  },
  'err.passwordMin8': {
    en: 'Password must be at least 8 characters long',
    ml: 'പാസ്‌വേഡ് കുറഞ്ഞത് 8 അക്ഷരങ്ങളെങ്കിലും ഉണ്ടായിരിക്കണം',
  },
  'err.selectCentre': {
    en: 'Please select your Akshaya Centre',
    ml: 'ദയവായി നിങ്ങളുടെ അക്ഷയ കേന്ദ്രം തിരഞ്ഞെടുക്കുക',
  },
  'err.createAccountFailed': {
    en: 'Failed to create account. Please try again.',
    ml: 'അക്കൗണ്ട് സൃഷ്ടിക്കുന്നതിൽ പരാജയപ്പെട്ടു. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.resetPasswordFailed': {
    en: 'Failed to reset password. Please verify your email and try again.',
    ml: 'പാസ്‌വേഡ് പുനഃസജ്ജമാക്കുന്നതിൽ പരാജയപ്പെട്ടു. ഇമെയിൽ പരിശോധിച്ച് വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.loadRequests': { en: 'Failed to load requests.', ml: 'അപേക്ഷകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadRequestsLater': {
    en: 'Failed to load requests. Please try again later.',
    ml: 'അപേക്ഷകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു. പിന്നീട് ശ്രമിക്കുക.',
  },
  'err.loadTimeline': { en: 'Failed to load timeline.', ml: 'ടൈംലൈൻ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadPopularServices': {
    en: 'Failed to load popular services.',
    ml: 'ജനപ്രിയ സേവനങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadRequestProgress': {
    en: 'Failed to load request progress.',
    ml: 'അപേക്ഷയുടെ പുരോഗതി ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadServicesLater': {
    en: 'Failed to load services. Please try again later.',
    ml: 'സേവനങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു. പിന്നീട് ശ്രമിക്കുക.',
  },
  'err.loadServiceDetails': {
    en: 'Failed to load service details.',
    ml: 'സേവന വിശദാംശങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadRequestDetails': {
    en: 'Failed to load request details.',
    ml: 'അപേക്ഷാ വിശദാംശങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.selectCentreFailed': {
    en: 'Failed to select centre.',
    ml: 'കേന്ദ്രം തിരഞ്ഞെടുക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.sendMessageFailed': {
    en: 'Failed to send message.',
    ml: 'സന്ദേശം അയയ്ക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.docUploadFailed': {
    en: 'Document upload failed. Check the file type and size for this requirement.',
    ml: 'രേഖ അപ്‌ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു. ഫയൽ തരവും വലുപ്പവും പരിശോധിക്കുക.',
  },
  'err.docChecksRequired': {
    en: 'Required document checks must pass before submission.',
    ml: 'സമർപ്പിക്കുന്നതിന് മുമ്പ് ആവശ്യമായ രേഖാ പരിശോധനകൾ പൂർത്തിയാക്കണം.',
  },
  'err.submitEnsureCentre': {
    en: 'Cannot submit. Ensure a centre is selected.',
    ml: 'സമർപ്പിക്കാൻ കഴിയില്ല. ഒരു കേന്ദ്രം തിരഞ്ഞെടുത്തിട്ടുണ്ടെന്ന് ഉറപ്പാക്കുക.',
  },
  'err.loadFamilyVault': {
    en: 'Failed to load family profiles and vault.',
    ml: 'കുടുംബ പ്രൊഫൈലുകളും വോൾട്ടും ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.deleteFamilyMember': {
    en: 'Failed to delete family member.',
    ml: 'കുടുംബാംഗത്തെ നീക്കം ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.deleteVaultDoc': {
    en: 'Failed to delete vault document.',
    ml: 'വോൾട്ട് രേഖ നീക്കം ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.downloadVaultDoc': {
    en: 'Failed to download vault document.',
    ml: 'വോൾട്ട് രേഖ ഡൗൺലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadNotifications': {
    en: 'Failed to load notifications.',
    ml: 'അറിയിപ്പുകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.markNotificationRead': {
    en: 'Failed to mark notification as read.',
    ml: 'അറിയിപ്പ് വായിച്ചതായി രേഖപ്പെടുത്തുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.markAllRead': {
    en: 'Failed to mark all as read.',
    ml: 'എല്ലാം വായിച്ചതായി രേഖപ്പെടുത്തുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.createTicket': {
    en: 'Failed to create ticket. Please try again.',
    ml: 'ടിക്കറ്റ് സൃഷ്ടിക്കുന്നതിൽ പരാജയപ്പെട്ടു. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.loadTicketDetails': {
    en: 'Failed to load ticket details.',
    ml: 'ടിക്കറ്റ് വിശദാംശങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadCentresList': {
    en: 'Failed to load Akshaya centres list. Please try again.',
    ml: 'അക്ഷയ കേന്ദ്രങ്ങളുടെ പട്ടിക ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.otpExpired': {
    en: 'OTP expired. The centre will request a new one.',
    ml: 'OTP കാലഹരണപ്പെട്ടു. കേന്ദ്രം പുതിയത് അഭ്യർത്ഥിക്കും.',
  },
  'err.otpInvalid6': {
    en: 'Please enter a valid 6-digit OTP.',
    ml: 'ദയവായി സാധുവായ 6 അക്ക OTP നൽകുക.',
  },
  'err.loadQueue': { en: 'Failed to load queue.', ml: 'ക്യൂ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadActivity': { en: 'Failed to load activity.', ml: 'പ്രവർത്തനങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadAuditLogs': { en: 'Failed to load audit logs.', ml: 'ഓഡിറ്റ് ലോഗുകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadTickets': { en: 'Failed to load tickets.', ml: 'ടിക്കറ്റുകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadTicketMessages': {
    en: 'Failed to load ticket messages.',
    ml: 'ടിക്കറ്റ് സന്ദേശങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.updateStatus': { en: 'Failed to update status.', ml: 'നില പുതുക്കുന്നതിൽ പരാജയപ്പെട്ടു.' },
  'err.loadAccountRequests': {
    en: 'Failed to load pending account requests.',
    ml: 'തീർപ്പുകൽപ്പിക്കാത്ത അക്കൗണ്ട് അഭ്യർത്ഥനകൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.fetchServicesCatalogue': {
    en: 'Failed to fetch services catalogue. Please verify backend connection.',
    ml: 'സേവന കാറ്റലോഗ് ലഭ്യമാക്കുന്നതിൽ പരാജയപ്പെട്ടു. ബാക്കെൻഡ് കണക്ഷൻ പരിശോധിക്കുക.',
  },

  // Auth pages & forms
  'auth.brandName': { en: 'Sahaya', ml: 'സഹായ' },
  'auth.brandSubtitle': { en: 'Sahaya Services', ml: 'സഹായ സേവനങ്ങൾ' },
  'auth.welcomeBack': { en: 'Welcome Back!', ml: 'വീണ്ടും സ്വാഗതം!' },
  'auth.helloWelcome': { en: 'Hello, Welcome!', ml: 'നമസ്കാരം, സ്വാഗതം!' },
  'auth.signIn': { en: 'Sign in', ml: 'സൈൻ ഇൻ ചെയ്യുക' },
  'auth.createAccount': { en: 'Create an account', ml: 'അക്കൗണ്ട് സൃഷ്ടിക്കുക' },
  'auth.createAccountShort': { en: 'Create account', ml: 'അക്കൗണ്ട് സൃഷ്ടിക്കുക' },
  'auth.yourEmail': { en: 'Your email', ml: 'നിങ്ങളുടെ ഇമെയിൽ' },
  'auth.password': { en: 'Password', ml: 'പാസ്‌വേഡ്' },
  'auth.confirm': { en: 'Confirm', ml: 'സ്ഥിരീകരിക്കുക' },
  'auth.fullName': { en: 'Full Name', ml: 'പൂർണ്ണ നാമം' },
  'auth.selectCentre': { en: 'Select an Akshaya Centre', ml: 'ഒരു അക്ഷയ കേന്ദ്രം തിരഞ്ഞെടുക്കുക' },
  'auth.employeeNotice': { en: 'Employee Notice:', ml: 'ജീവനക്കാരുടെ അറിയിപ്പ്:' },
  'auth.managerNotice': { en: 'Manager Notice:', ml: 'മാനേജർ അറിയിപ്പ്:' },
  'auth.passwordResetSuccess': { en: 'Password Reset Successful', ml: 'പാസ്‌വേഡ് പുനഃസജ്ജമാക്കൽ വിജയിച്ചു' },
  'auth.passwordRecovery': { en: 'Password Recovery', ml: 'പാസ്‌വേഡ് വീണ്ടെടുക്കൽ' },
  'auth.emailPlaceholder': { en: 'example@gmail.com', ml: 'example@gmail.com' },
  'auth.namePlaceholder': { en: 'John Doe', ml: 'രാഹുൽ നായർ' },
  'auth.recoveryEmailPlaceholder': { en: 'name@example.com', ml: 'name@example.com' },
  'auth.min6Placeholder': { en: 'At least 6 characters', ml: 'കുറഞ്ഞത് 6 അക്ഷരങ്ങൾ' },
  'auth.reenterPassword': { en: 'Re-enter new password', ml: 'പുതിയ പാസ്‌വേഡ് വീണ്ടും നൽകുക' },

  // Citizen Dashboard & Requests
  'citizen.needsAction': { en: 'Needs Action', ml: 'നടപടി ആവശ്യമാണ്' },
  'citizen.requiresAttention': { en: 'Requires your attention', ml: 'നിങ്ങളുടെ ശ്രദ്ധ ആവശ്യമാണ്' },
  'citizen.inProgress': { en: 'In Progress', ml: 'പുരോഗതിയിലാണ്' },
  'citizen.beingProcessed': { en: 'Being processed', ml: 'പ്രോസസ്സ് ചെയ്യുന്നു' },
  'citizen.completed': { en: 'Completed', ml: 'പൂർത്തിയായി' },
  'citizen.successfullyResolved': { en: 'Successfully resolved', ml: 'വിജയകരമായി പൂർത്തിയാക്കി' },
  'citizen.drafts': { en: 'Drafts', ml: 'കരടുകൾ' },
  'citizen.notSubmitted': { en: 'Not yet submitted', ml: 'ഇതുവരെ സമർപ്പിച്ചിട്ടില്ല' },
  'citizen.requestsNeedingAttention': {
    en: 'Requests requiring your attention',
    ml: 'നിങ്ങളുടെ ശ്രദ്ധ ആവശ്യമുള്ള അപേക്ഷകൾ',
  },
  'citizen.actionRequired': { en: 'Action Required', ml: 'നടപടി ആവശ്യമാണ്' },
  'citizen.recentActivity': { en: 'Recent activity', ml: 'സമീപകാല പ്രവർത്തനങ്ങൾ' },
  'citizen.popularServices': { en: 'Popular services', ml: 'ജനപ്രിയ സേവനങ്ങൾ' },
  'citizen.requestProgress': { en: 'Request progress', ml: 'അപേക്ഷാ പുരോഗതി' },
  'citizen.submitted': { en: 'Submitted', ml: 'സമർപ്പിച്ചു' },
  'citizen.processing': { en: 'Processing', ml: 'പ്രോസസ്സ് ചെയ്യുന്നു' },
  'citizen.notifyUpdate': {
    en: 'We will notify you once there is an update.',
    ml: 'പുതിയ വിവരങ്ങൾ ഉണ്ടാകുമ്പോൾ ഞങ്ങൾ നിങ്ങളെ അറിയിക്കും.',
  },
  'citizen.quickHelp': { en: 'Quick help', ml: 'പെട്ടെന്നുള്ള സഹായം' },
  'citizen.allCaughtUp': { en: 'All caught up', ml: 'എല്ലാം പൂർത്തിയായി' },
  'citizen.noActiveRequests': { en: 'No active requests', ml: 'സജീവ അപേക്ഷകളൊന്നുമില്ല' },

  // My Requests
  'citizen.myRequestsTitle': { en: 'My Requests', ml: 'എന്റെ അപേക്ഷകൾ' },
  'citizen.myRequestsSubtitle': {
    en: 'Track and manage all your service requests in one place.',
    ml: 'നിങ്ങളുടെ എല്ലാ സേവന അപേക്ഷകളും ഒരിടത്ത് നിന്ന് പരിശോധിക്കുക.',
  },
  'citizen.searchRequestsPlaceholder': {
    en: 'Search by service name or request ID...',
    ml: 'സേവനത്തിന്റെ പേര് അല്ലെങ്കിൽ അപേക്ഷ ഐഡി ഉപയോഗിച്ച് തിരയുക...',
  },
  'citizen.allServices': { en: 'All Services', ml: 'എല്ലാ സേവനങ്ങളും' },
  'citizen.allStatuses': { en: 'All Statuses', ml: 'എല്ലാ നിലകളും' },
  'citizen.allTime': { en: 'All Time', ml: 'എല്ലാ സമയവും' },
  'citizen.last7Days': { en: 'Last 7 Days', ml: 'കഴിഞ്ഞ 7 ദിവസം' },
  'citizen.last30Days': { en: 'Last 30 Days', ml: 'കഴിഞ്ഞ 30 ദിവസം' },
  'citizen.last90Days': { en: 'Last 90 Days', ml: 'കഴിഞ്ഞ 90 ദിവസം' },
  'citizen.requestId': { en: 'Request ID', ml: 'അപേക്ഷ ഐഡി' },
  'citizen.submittedOn': { en: 'Submitted On', ml: 'സമർപ്പിച്ച തീയതി' },
  'citizen.lastUpdated': { en: 'Last Updated', ml: 'അവസാനം പുതുക്കിയത്' },

  // New Request & Request Detail
  'citizen.newRequestTitle': { en: 'New Service Request', ml: 'പുതിയ സേവന അപേക്ഷ' },
  'citizen.reviewRequirements': { en: 'Review Requirements', ml: 'ആവശ്യകതകൾ പരിശോധിക്കുക' },
  'citizen.ensureMandatoryDocs': {
    en: 'Ensure you have all mandatory documents ready.',
    ml: 'ആവശ്യമായ എല്ലാ രേഖകളും കൈവശമുണ്ടെന്ന് ഉറപ്പാക്കുക.',
  },
  'citizen.requiredDocuments': { en: 'Required Documents', ml: 'ആവശ്യമായ രേഖകൾ' },
  'citizen.required': { en: 'Required', ml: 'നിർബന്ധം' },
  'citizen.noMandatoryDocs': {
    en: 'No mandatory documents required for this service.',
    ml: 'ഈ സേവനത്തിന് നിർബന്ധിത രേഖകൾ ആവശ്യമില്ല.',
  },
  'citizen.selectAkshayaCentre': { en: 'Select Akshaya Centre', ml: 'അക്ഷയ കേന്ദ്രം തിരഞ്ഞെടുക്കുക' },
  'citizen.chooseSupportingCentre': {
    en: 'Choose a centre that supports this service.',
    ml: 'ഈ സേവനം നൽകുന്ന ഒരു കേന്ദ്രം തിരഞ്ഞെടുക്കുക.',
  },
  'citizen.assignedCentreHelp': {
    en: 'Assigned authorized processing centre for digital applications.',
    ml: 'ഡിജിറ്റൽ അപേക്ഷകൾക്കായി നിയോഗിച്ച അംഗീകൃത കേന്ദ്രം.',
  },
  'citizen.uploadDocuments': { en: 'Upload Documents', ml: 'രേഖകൾ അപ്‌ലോഡ് ചെയ്യുക' },
  'citizen.provideRequiredDocs': {
    en: 'Provide the required documents for your application.',
    ml: 'നിങ്ങളുടെ അപേക്ഷയ്ക്ക് ആവശ്യമായ രേഖകൾ നൽകുക.',
  },
  'citizen.chooseFromVault': {
    en: 'Choose from Private Vault...',
    ml: 'സ്വകാര്യ വോൾട്ടിൽ നിന്ന് തിരഞ്ഞെടുക്കുക...',
  },
  'citizen.reviewSubmit': { en: 'Review & Submit', ml: 'പരിശോധിച്ച് സമർപ്പിക്കുക' },
  'citizen.verifyBeforeSubmit': {
    en: 'Verify your request details before submitting.',
    ml: 'സമർപ്പിക്കുന്നതിന് മുമ്പ് അപേക്ഷാ വിവരങ്ങൾ പരിശോധിക്കുക.',
  },
  'citizen.baseFee': { en: 'Base Fee', ml: 'അടിസ്ഥാന ഫീസ്' },
  'citizen.selectedCentre': { en: 'Selected Centre', ml: 'തിരഞ്ഞെടുത്ത കേന്ദ്രം' },
  'citizen.uploadedDocs': { en: 'Uploaded Documents', ml: 'അപ്‌ലോഡ് ചെയ്ത രേഖകൾ' },
  'citizen.requestCompleted': { en: 'Request Completed', ml: 'അപേക്ഷ പൂർത്തിയായി' },
  'citizen.otpRequestedTitle': {
    en: 'OTP Requested for Portal Processing',
    ml: 'പോർട്ടൽ പ്രോസസ്സിംഗിനായി OTP അഭ്യർത്ഥിച്ചു',
  },
  'citizen.otpRequestedDesc': {
    en: 'The Akshaya staff member needs the OTP sent to your phone to continue.',
    ml: 'തുടരുന്നതിന് നിങ്ങളുടെ ഫോണിലേക്ക് വന്ന OTP അക്ഷയ ജീവനക്കാരന് ആവശ്യമാണ്.',
  },
  'citizen.noDocsRequired': {
    en: 'No documents are required for this service.',
    ml: 'ഈ സേവനത്തിന് രേഖകൾ ആവശ്യമില്ല.',
  },
  'citizen.documentChecks': { en: 'Document Checks', ml: 'രേഖാ പരിശോധനകൾ' },
  'citizen.noCentresAvailable': {
    en: 'No centres available for this service.',
    ml: 'ഈ സേവനത്തിന് കേന്ദ്രങ്ങൾ ലഭ്യമല്ല.',
  },
  'citizen.payments': { en: 'Payments', ml: 'പേയ്‌മെന്റുകൾ' },
  'citizen.noPaymentRequested': {
    en: 'No payment requested yet.',
    ml: 'ഇതുവരെ പേയ്‌മെന്റ് ആവശ്യപ്പെട്ടിട്ടില്ല.',
  },
  'citizen.ratingLabel': { en: 'Rating (1–5):', ml: 'റേറ്റിംഗ് (1–5):' },
  'citizen.noMessagesYet': { en: 'No messages yet.', ml: 'ഇതുവരെ സന്ദേശങ്ങളില്ല.' },
  'citizen.optionalFeedback': { en: 'Optional feedback...', ml: 'അഭിപ്രായം (ഓപ്ഷണൽ)...' },
  'citizen.writeRequestMessage': { en: 'Write a request message', ml: 'ഒരു സന്ദേശം എഴുതുക' },

  // Family & Vault
  'family.relationship': { en: 'Relationship', ml: 'ബന്ധം' },
  'family.spouse': { en: 'Spouse', ml: 'ഭാര്യ / ഭർത്താവ്' },
  'family.child': { en: 'Child', ml: 'മകൻ / മകൾ' },
  'family.parent': { en: 'Parent', ml: 'മാതാപിതാക്കൾ' },
  'family.other': { en: 'Other', ml: 'മറ്റുള്ളവ' },
  'family.dob': { en: 'Date of Birth', ml: 'ജനനത്തീയതി' },
  'family.maskedIdOptional': { en: 'Masked ID (optional)', ml: 'മാസ്ക്ഡ് ഐഡി (ഓപ്ഷണൽ)' },
  'family.maskedIdPlaceholder': { en: 'XXXX-1234', ml: 'XXXX-1234' },
  'family.noMembers': { en: 'No family members added yet.', ml: 'കുടുംബാംഗങ്ങളെ ഇതുവരെ ചേർത്തിട്ടില്ല.' },
  'vault.documentType': { en: 'Document Type', ml: 'രേഖയുടെ തരം' },
  'vault.docTypePlaceholder': { en: 'e.g. Aadhaar, Ration Card', ml: 'ഉദാ: ആധാർ, റേഷൻ കാർഡ്' },
  'vault.person': { en: 'Person', ml: 'വ്യക്തി' },
  'vault.expiryOptional': { en: 'Expiry Date (optional)', ml: 'കാലാവധി തീയതി (ഓപ്ഷണൽ)' },
  'vault.filePdfImage': { en: 'File (PDF/Image)', ml: 'ഫയൽ (PDF/ചിത്രം)' },
  'vault.empty': { en: 'Your private vault is empty.', ml: 'നിങ്ങളുടെ സ്വകാര്യ വോൾട്ട് ശൂന്യമാണ്.' },

  // Notifications
  'notifications.title': { en: 'Notifications', ml: 'അറിയിപ്പുകൾ' },
  'notifications.subtitle': {
    en: 'Stay updated on your requests, services and important updates.',
    ml: 'നിങ്ങളുടെ അപേക്ഷകളെയും സേവനങ്ങളെയും കുറിച്ചുള്ള പുതിയ വിവരങ്ങൾ അറിയുക.',
  },
  'notifications.empty': { en: 'No notifications', ml: 'അറിയിപ്പുകളൊന്നുമില്ല' },
  'notifications.requiredAction': { en: 'Required Action', ml: 'നടപടി ആവശ്യമാണ്' },
  'notifications.reviewProceed': {
    en: 'Please review the request details and take necessary action to proceed.',
    ml: 'തുടരുന്നതിന് ദയവായി അപേക്ഷാ വിവരങ്ങൾ പരിശോധിച്ച് ആവശ്യമായ നടപടി സ്വീകരിക്കുക.',
  },
  'notifications.needHelp': { en: 'Need help?', ml: 'സഹായം ആവശ്യമുണ്ടോ?' },
  'notifications.helpTip': {
    en: "If you're unsure about the required documents, visit our Help & Support section.",
    ml: 'ആവശ്യമായ രേഖകളെക്കുറിച്ച് സംശയമുണ്ടെങ്കിൽ സഹായ വിഭാഗം സന്ദർശിക്കുക.',
  },
  'notifications.selectToView': {
    en: 'Select a notification to view details',
    ml: 'വിശദാംശങ്ങൾ കാണാൻ ഒരു അറിയിപ്പ് തിരഞ്ഞെടുക്കുക',
  },

  // Profile
  'profile.title': { en: 'Profile', ml: 'പ്രൊഫൈൽ' },
  'profile.subtitle': {
    en: 'Manage your personal information and contact details.',
    ml: 'നിങ്ങളുടെ വ്യക്തിഗത വിവരങ്ങളും വിലാസവും നിയന്ത്രിക്കുക.',
  },
  'profile.change': { en: 'Change', ml: 'മാറ്റുക' },
  'profile.removePhoto': { en: 'Remove Photo', ml: 'ഫോട്ടോ നീക്കം ചെയ്യുക' },
  'profile.personalInfo': { en: 'Personal Information', ml: 'വ്യക്തിഗത വിവരങ്ങൾ' },
  'profile.phoneNumber': { en: 'Phone Number', ml: 'ഫോൺ നമ്പർ' },
  'profile.notProvided': { en: 'Not provided', ml: 'നൽകിയിട്ടില്ല' },
  'profile.emailAddress': { en: 'Email Address', ml: 'ഇമെയിൽ വിലാസം' },
  'profile.linkedInfo': { en: 'Linked Information', ml: 'ബന്ധിപ്പിച്ച വിവരങ്ങൾ' },
  'profile.aadhaarNumber': { en: 'Aadhaar Number', ml: 'ആധാർ നമ്പർ' },
  'profile.mobileNumber': { en: 'Mobile Number', ml: 'മൊബൈൽ നമ്പർ' },
  'profile.addressInfo': { en: 'Address Information', ml: 'വിലാസ വിവരങ്ങൾ' },
  'profile.noAddress': { en: 'No address provided', ml: 'വിലാസം നൽകിയിട്ടില്ല' },
  'profile.deleteAccount': { en: 'Delete Account', ml: 'അക്കൗണ്ട് ഇല്ലാതാക്കുക' },
  'profile.deleteAccountDesc': {
    en: 'Permanently delete your account and all associated data.',
    ml: 'നിങ്ങളുടെ അക്കൗണ്ടും അനുബന്ധ വിവരങ്ങളും സ്ഥിരമായി നീക്കം ചെയ്യുക.',
  },
  'profile.closeDialog': { en: 'Close dialog', ml: 'ഡയലോഗ് അടയ്ക്കുക' },
  'profile.enterFullName': { en: 'Enter your full name', ml: 'നിങ്ങളുടെ പൂർണ്ണ നാമം നൽകുക' },
  'profile.enterPhone': { en: 'Enter your phone number', ml: 'നിങ്ങളുടെ ഫോൺ നമ്പർ നൽകുക' },
  'profile.enterAddress': { en: 'Enter your full address', ml: 'നിങ്ങളുടെ പൂർണ്ണ വിലാസം നൽകുക' },

  // Schemes & Services Catalogue
  'schemes.noQuestions': {
    en: 'No eligibility questions configured for this scheme.',
    ml: 'ഈ പദ്ധതിക്കായി യോഗ്യതാ ചോദ്യങ്ങളൊന്നും സജ്ജീകരിച്ചിട്ടില്ല.',
  },
  'schemes.searchPlaceholder': {
    en: 'Search schemes or departments...',
    ml: 'പദ്ധതികളോ വകുപ്പുകളോ തിരയുക...',
  },
  'schemes.categoryPlaceholder': {
    en: 'Filter by category...',
    ml: 'വിഭാഗം അനുസരിച്ച് ഫിൽട്ടർ ചെയ്യുക...',
  },
  'services.title': { en: 'Services', ml: 'സേവനങ്ങൾ' },
  'services.subtitle': {
    en: 'Browse and apply for government services online.',
    ml: 'ഓൺലൈനായി സർക്കാർ സേവനങ്ങൾ തിരഞ്ഞെടുത്ത് അപേക്ഷിക്കുക.',
  },
  'services.findApply': {
    en: 'Find the service you need and apply in a few simple steps.',
    ml: 'ആവശ്യമായ സേവനം കണ്ടെത്തി ലളിതമായ ഘട്ടങ്ങളിലൂടെ അപേക്ഷിക്കുക.',
  },
  'services.searchPlaceholder': {
    en: 'Search services by name...',
    ml: 'സേവനത്തിന്റെ പേര് ഉപയോഗിച്ച് തിരയുക...',
  },
  'services.sortBy': { en: 'Sort by', ml: 'ക്രമീകരിക്കുക' },
  'services.popular': { en: 'Popular', ml: 'ജനപ്രിയം' },
  'services.nameAsc': { en: 'Name (A-Z)', ml: 'പേര് (A-Z)' },
  'services.nameDesc': { en: 'Name (Z-A)', ml: 'പേര് (Z-A)' },
  'services.feeAsc': { en: 'Fee (Low to High)', ml: 'ഫീസ് (കുറഞ്ഞതിൽ നിന്ന് കൂടുതൽ)' },
  'services.feeDesc': { en: 'Fee (High to Low)', ml: 'ഫീസ് (കൂടുതലിൽ നിന്ന് കുറഞ്ഞത്)' },
  'services.view': { en: 'View', ml: 'കാണുക' },
  'services.fee': { en: 'Fee', ml: 'ഫീസ്' },
  'services.gridView': { en: 'Grid view', ml: 'ഗ്രിഡ് കാഴ്ച' },
  'services.listView': { en: 'List view', ml: 'ലിസ്റ്റ് കാഴ്ച' },
  'services.noneFound': { en: 'No services found', ml: 'സേവനങ്ങളൊന്നും കണ്ടെത്തിയില്ല' },
  'services.docRequirements': { en: 'Document Requirements', ml: 'ആവശ്യമായ രേഖകൾ' },
  'services.ensureDocsAvailable': {
    en: 'Please ensure you have these documents available before initiating your request.',
    ml: 'അപേക്ഷ ആരംഭിക്കുന്നതിന് മുമ്പ് ഈ രേഖകൾ കൈവശമുണ്ടെന്ന് ഉറപ്പാക്കുക.',
  },

  // Support & Tickets
  'support.title': { en: 'Help & Support', ml: 'സഹായവും പിന്തുണയും' },
  'support.subtitle': {
    en: 'Find answers, get help or reach out to our support team.',
    ml: 'ഉത്തരങ്ങൾ കണ്ടെത്തുക, അല്ലെങ്കിൽ ഞങ്ങളുടെ പിന്തുണാ ടീമുമായി ബന്ധപ്പെടുക.',
  },
  'support.faqs': { en: 'FAQs', ml: 'പതിവ് ചോദ്യങ്ങൾ' },
  'support.faqsDesc': { en: 'Find answers to common questions.', ml: 'സാധാരണ ചോദ്യങ്ങൾക്ക് ഉത്തരം കണ്ടെത്തുക.' },
  'support.contactSupport': { en: 'Contact Support', ml: 'പിന്തുണയുമായി ബന്ധപ്പെടുക' },
  'support.contactDesc': {
    en: 'Get help from our support team.',
    ml: 'ഞങ്ങളുടെ പിന്തുണാ ടീമിൽ നിന്ന് സഹായം നേടുക.',
  },
  'support.popularQuestions': { en: 'Popular Questions', ml: 'പ്രധാന ചോദ്യങ്ങൾ' },
  'support.raiseTicket': { en: 'Raise a Support Ticket', ml: 'സഹായ ടിക്കറ്റ് സമർപ്പിക്കുക' },
  'support.raiseTicketDesc': {
    en: 'Need help with a specific request? Describe your issue below.',
    ml: 'ഒരു അപേക്ഷയുമായി ബന്ധപ്പെട്ട് സഹായം ആവശ്യമുണ്ടോ? നിങ്ങളുടെ പ്രശ്നം താഴെ വിവരിക്കുക.',
  },
  'support.subject': { en: 'Subject', ml: 'വിഷയം' },
  'support.subjectPlaceholder': {
    en: 'Brief description of the issue',
    ml: 'പ്രശ്നത്തിന്റെ ചുരുങ്ങിയ വിവരണം',
  },
  'support.linkRequest': { en: 'Link to Request (Optional)', ml: 'അപേക്ഷയുമായി ബന്ധിപ്പിക്കുക (ഓപ്ഷണൽ)' },
  'support.noRequestLinked': { en: '-- No Request Linked --', ml: '-- അപേക്ഷ ബന്ധിപ്പിച്ചിട്ടില്ല --' },
  'support.description': { en: 'Description', ml: 'വിവരണം' },
  'support.descriptionPlaceholder': {
    en: 'Provide detailed information...',
    ml: 'വിശദമായ വിവരങ്ങൾ നൽകുക...',
  },
  'support.yourTickets': { en: 'Your Tickets', ml: 'നിങ്ങളുടെ ടിക്കറ്റുകൾ' },
  'support.noTicketsFound': { en: 'No tickets found', ml: 'ടിക്കറ്റുകളൊന്നും കണ്ടെത്തിയില്ല' },
  'support.needMoreHelp': { en: 'Need more help? Reach out to us.', ml: 'കൂടുതൽ സഹായം ആവശ്യമുണ്ടോ? ഞങ്ങളെ ബന്ധപ്പെടുക.' },
  'support.callUs': { en: 'Call Us', ml: 'വിളിക്കുക' },
  'support.callHours': { en: 'Mon - Fri, 9:00 AM - 6:00 PM', ml: 'തിങ്കൾ - വെള്ളി, രാവിലെ 9:00 - വൈകിട്ട് 6:00' },
  'support.emailUs': { en: 'Email Us', ml: 'ഇമെയിൽ അയയ്ക്കുക' },
  'support.emailResponse': {
    en: 'We usually respond within 24 hours',
    ml: 'സാധാരണയായി 24 മണിക്കൂറിനുള്ളിൽ മറുപടി നൽകും',
  },
  'support.visitCentre': { en: 'Visit a Service Center', ml: 'സേവന കേന്ദ്രം സന്ദർശിക്കുക' },
  'support.findNearest': { en: 'Find your nearest center', ml: 'അടുത്തുള്ള കേന്ദ്രം കണ്ടെത്തുക' },
  'support.ticketNoMessages': {
    en: 'No messages yet. Support will reply here.',
    ml: 'ഇതുവരെ സന്ദേശങ്ങളില്ല. പിന്തുണാ ടീം ഇവിടെ മറുപടി നൽകും.',
  },
  'support.typeMessage': { en: 'Type your message...', ml: 'നിങ്ങളുടെ സന്ദേശം ടൈപ്പ് ചെയ്യുക...' },

  // Employee pages
  'emp.newIntake': { en: 'New Intake', ml: 'പുതിയ അപേക്ഷകൾ' },
  'emp.awaitingAcceptance': { en: 'Awaiting acceptance', ml: 'സ്വീകരിക്കാൻ കാത്തിരിക്കുന്നു' },
  'emp.currentlyProcessing': { en: 'Currently processing', ml: 'പ്രോസസ്സ് ചെയ്യുന്നു' },
  'emp.awaitingCitizen': { en: 'Awaiting Citizen', ml: 'പൗരന്റെ മറുപടിക്കായി' },
  'emp.needsAction': { en: 'Needs action', ml: 'നടപടി ആവശ്യമാണ്' },
  'emp.resolvedToday': { en: 'Resolved today', ml: 'ഇന്ന് പൂർത്തിയാക്കിയവ' },
  'emp.needsAttention': { en: 'Needs Attention', ml: 'ശ്രദ്ധ ആവശ്യമാണ്' },
  'emp.recentActivity': { en: 'Recent Activity', ml: 'സമീപകാല പ്രവർത്തനങ്ങൾ' },
  'emp.queueClear': { en: 'Queue is clear', ml: 'ക്യൂ ശൂന്യമാണ്' },
  'emp.noActivity': { en: 'No activity', ml: 'പ്രവർത്തനങ്ങളൊന്നുമില്ല' },
  'emp.centreRequestsTitle': { en: 'Akshaya Centre Requests', ml: 'അക്ഷയ കേന്ദ്ര അപേക്ഷകൾ' },
  'emp.noRequestsFound': { en: 'No requests found', ml: 'അപേക്ഷകളൊന്നും കണ്ടെത്തിയില്ല' },
  'emp.adjustFilters': {
    en: 'Try adjusting your filters or search query.',
    ml: 'ഫിൽട്ടറുകളോ തിരയൽ പദമോ മാറ്റി ശ്രമിക്കുക.',
  },
  'emp.submitted': { en: 'Submitted', ml: 'സമർപ്പിച്ചു' },
  'emp.searchRequests': { en: 'Search requests...', ml: 'അപേക്ഷകൾ തിരയുക...' },
  'workspace.loading': { en: 'Loading Workspace...', ml: 'വർക്ക്‌സ്‌പേസ് ലോഡ് ചെയ്യുന്നു...' },
  'workspace.notFound': { en: 'Request Not Found', ml: 'അപേക്ഷ കണ്ടെത്തിയില്ല' },
  'workspace.otpRelay': { en: 'Government Portal OTP Relay', ml: 'സർക്കാർ പോർട്ടൽ OTP റിലേ' },
  'workspace.otpMaxAttempts': {
    en: 'Maximum OTP verification attempts reached (3 failed attempts).',
    ml: 'പരമാവധി OTP പരിശോധനാ ശ്രമങ്ങൾ കഴിഞ്ഞു (3 തവണ പരാജയപ്പെട്ടു).',
  },
  'workspace.otpBlockedHelp': {
    en: 'Further OTP requests are blocked for this application. Please contact your Centre Manager to proceed or review the application with the citizen.',
    ml: 'ഈ അപേക്ഷയ്ക്ക് തുടർന്നുള്ള OTP അഭ്യർത്ഥനകൾ തടഞ്ഞിരിക്കുന്നു. തുടരുന്നതിന് കേന്ദ്ര മാനേജരുമായി ബന്ധപ്പെടുക.',
  },
  'workspace.otpUsedSuccess': {
    en: 'Last OTP was successfully used. You can request another if needed by the portal.',
    ml: 'അവസാന OTP വിജയകരമായി ഉപയോഗിച്ചു. പോർട്ടലിന് ആവശ്യമെങ്കിൽ മറ്റൊന്ന് അഭ്യർത്ഥിക്കാം.',
  },
  'workspace.otpExpiredHelp': {
    en: 'Last OTP expired without resolution. You can request a new OTP.',
    ml: 'അവസാന OTP കാലഹരണപ്പെട്ടു. നിങ്ങൾക്ക് പുതിയ OTP അഭ്യർത്ഥിക്കാം.',
  },
  'workspace.docsArchived': { en: 'Applicant Documents Archived', ml: 'അപേക്ഷകന്റെ രേഖകൾ ശേഖരിച്ചു' },
  'workspace.note': { en: 'Note:', ml: 'കുറിപ്പ്:' },
  'workspace.moreActions': {
    en: 'More actions (Interactions, Payments, Messages, History)',
    ml: 'കൂടുതൽ നടപടികൾ (സന്ദർശനങ്ങൾ, പേയ്‌മെന്റ്, സന്ദേശങ്ങൾ, ചരിത്രം)',
  },
  'workspace.instructions': { en: 'Instructions:', ml: 'നിർദ്ദേശങ്ങൾ:' },
  'workspace.noMessages': { en: 'No messages exchanged yet.', ml: 'ഇതുവരെ സന്ദേശങ്ങളൊന്നുമില്ല.' },
  'workspace.requestDocCorrection': { en: 'Request Document Correction', ml: 'രേഖ തിരുത്തൽ ആവശ്യപ്പെടുക' },
  'workspace.quickTemplates': { en: 'Quick Templates', ml: 'ദ്രുത ടെംപ്ലേറ്റുകൾ' },
  'workspace.specificCorrectionReason': {
    en: 'Specific Correction Reason',
    ml: 'തിരുത്തലിനുള്ള വ്യക്തമായ കാരണം',
  },
  'workspace.requireVisit': { en: 'Require Citizen Centre Visit', ml: 'പൗരൻ കേന്ദ്രത്തിൽ വരണം' },
  'workspace.interactionType': { en: 'Interaction Type', ml: 'സന്ദർശന തരം' },
  'workspace.reasonForVisit': { en: 'Reason for Visit', ml: 'സന്ദർശന കാരണം' },
  'workspace.citizenInstructionsOpt': {
    en: 'Citizen Instructions (Optional)',
    ml: 'പൗരനുള്ള നിർദ്ദേശങ്ങൾ (ഓപ്ഷണൽ)',
  },
  'workspace.officialReason': { en: 'Official Reason', ml: 'ഔദ്യോഗിക കാരണം' },
  'workspace.collectionInstructions': { en: 'Collection Instructions', ml: 'ശേഖരണ നിർദ്ദേശങ്ങൾ' },
  'workspace.completionNoteOpt': {
    en: 'Completion Note (Optional)',
    ml: 'പൂർത്തീകരണ കുറിപ്പ് (ഓപ്ഷണൽ)',
  },
  'workspace.openChat': { en: 'Open Chat with Citizen', ml: 'പൗരനുമായി ചാറ്റ് തുറക്കുക' },
  'workspace.copyClipboard': { en: 'Copy to clipboard', ml: 'ക്ലിപ്പ്ബോർഡിലേക്ക് പകർത്തുക' },
  'workspace.enlargePreview': { en: 'Click to enlarge preview', ml: 'വലുതായി കാണാൻ ക്ലിക്ക് ചെയ്യുക' },
  'workspace.closePreview': { en: 'Close preview', ml: 'പ്രിവ്യൂ അടയ്ക്കുക' },

  // Shared components
  'otp.sentToCentre': { en: 'OTP sent to the centre', ml: 'OTP കേന്ദ്രത്തിലേക്ക് അയച്ചു' },
  'otp.staffCanProceed': {
    en: 'The staff member can now proceed with portal submission.',
    ml: 'ജീവനക്കാരന് ഇപ്പോൾ പോർട്ടൽ സമർപ്പണവുമായി മുന്നോട്ട് പോകാം.',
  },
  'otp.timeRemaining': { en: 'Time remaining:', ml: 'ബാക്കിയുള്ള സമയം:' },
  'doc.remarks': { en: 'Remarks:', ml: 'കുറിപ്പുകൾ:' },
  'doc.dropOrBrowse': {
    en: 'Drop file here or click to browse',
    ml: 'ഫയൽ ഇവിടെ ഇടുക അല്ലെങ്കിൽ തിരഞ്ഞെടുക്കാൻ ക്ലിക്ക് ചെയ്യുക',
  },
  'doc.removeStaged': { en: 'Remove staged file', ml: 'ഫയൽ നീക്കം ചെയ്യുക' },
  'chat.messages': { en: 'Messages', ml: 'സന്ദേശങ്ങൾ' },
  'chat.acceptedConversations': {
    en: 'Accepted request conversations',
    ml: 'സ്വീകരിച്ച അപേക്ഷകളിലെ സംഭാഷണങ്ങൾ',
  },
  'chat.noConversations': { en: 'No conversations yet', ml: 'ഇതുവരെ സംഭാഷണങ്ങളില്ല' },
  'chat.noMessagesThread': {
    en: 'No messages in this thread yet. Send a message to start.',
    ml: 'ഈ സംഭാഷണത്തിൽ ഇതുവരെ സന്ദേശങ്ങളില്ല. തുടങ്ങാൻ ഒരു സന്ദേശം അയയ്ക്കുക.',
  },
  'chat.shiftEnterHint': { en: 'Shift + Enter for new line', ml: 'പുതിയ വരിക്ക് Shift + Enter' },
  'chat.openChat': { en: 'Open Chat', ml: 'ചാറ്റ് തുറക്കുക' },
  'chat.serviceRequestChat': { en: 'Service Request Chat', ml: 'സേവന അപേക്ഷാ ചാറ്റ്' },
  'chat.backToList': { en: 'Back to conversations list', ml: 'സംഭാഷണങ്ങളുടെ പട്ടികയിലേക്ക് മടങ്ങുക' },
  'chat.viewRequest': { en: 'View Request', ml: 'അപേക്ഷ കാണുക' },
  'chat.closeChat': { en: 'Close chat', ml: 'ചാറ്റ് അടയ്ക്കുക' },
  'chat.writeMessageHint': {
    en: 'Write a message... (Enter to send)',
    ml: 'സന്ദേശം എഴുതുക... (അയയ്ക്കാൻ Enter)',
  },
  'chat.sendMessage': { en: 'Send message', ml: 'സന്ദേശം അയയ്ക്കുക' },
  'chart.requestActivity': { en: 'Request Activity', ml: 'അപേക്ഷാ പ്രവർത്തനം' },
  'gauge.actionNeeded': { en: 'Action Needed', ml: 'നടപടി ആവശ്യമാണ്' },
  'gauge.total': { en: 'Total', ml: 'ആകെ' },
  'brand.emblemAlt': { en: 'Akshaya Kerala Emblem', ml: 'അക്ഷയ കേരള ചിഹ്നം' },

  // Admin pages & components
  'admin.auditLogsTitle': { en: 'Audit Logs', ml: 'ഓഡിറ്റ് ലോഗുകൾ' },
  'admin.auditLogsSubtitle': {
    en: 'Review system activity and administrative actions',
    ml: 'സിസ്റ്റം പ്രവർത്തനങ്ങളും ഭരണപരമായ നടപടികളും പരിശോധിക്കുക',
  },
  'admin.timestamp': { en: 'Timestamp', ml: 'സമയം' },
  'admin.resource': { en: 'Resource', ml: 'റിസോഴ്സ്' },
  'admin.actorId': { en: 'Actor ID', ml: 'ആക്ടർ ഐഡി' },
  'admin.details': { en: 'Details', ml: 'വിശദാംശങ്ങൾ' },
  'admin.centreCaseload': { en: 'Centre Caseload', ml: 'കേന്ദ്രത്തിലെ അപേക്ഷാ ഭാരം' },
  'admin.centreStaff': { en: 'Centre Staff', ml: 'കേന്ദ്ര ജീവനക്കാർ' },
  'admin.operatorsTaking': { en: 'Operators taking requests', ml: 'അപേക്ഷകൾ സ്വീകരിക്കുന്ന ജീവനക്കാർ' },
  'admin.staleEscalations': { en: 'Stale Escalations', ml: 'കാലതാമസമുള്ള അപേക്ഷകൾ' },
  'admin.delayedRequests': { en: 'Delayed citizen requests', ml: 'വൈകിയ പൗര അപേക്ഷകൾ' },
  'admin.pendingSignups': { en: 'Pending Signups', ml: 'അംഗീകാരം കാത്തിരിക്കുന്ന രജിസ്ട്രേഷനുകൾ' },
  'admin.staffJoining': { en: 'Staff joining this centre', ml: 'ഈ കേന്ദ്രത്തിൽ ചേരുന്ന ജീവനക്കാർ' },
  'admin.centreVelocity': {
    en: 'Centre Application Velocity & Fulfillment',
    ml: 'കേന്ദ്രത്തിലെ അപേക്ഷാ വേഗതയും പൂർത്തീകരണവും',
  },
  'admin.intake': { en: 'Intake', ml: 'സ്വീകരിച്ചവ' },
  'admin.fulfilled': { en: 'Fulfilled', ml: 'പൂർത്തിയാക്കിയവ' },
  'admin.totalWeeklyVolume': { en: 'Total Weekly Volume:', ml: 'ആഴ്ചയിലെ ആകെ അപേക്ഷകൾ:' },
  'admin.operatorCaseload': { en: 'Operator Caseload', ml: 'ജീവനക്കാരുടെ ജോലിഭാരം' },
  'admin.centreAnalytics': { en: 'Centre Analytics', ml: 'കേന്ദ്ര വിശകലനം' },
  'admin.workingDays': { en: 'Working Days', ml: 'പ്രവർത്തി ദിവസങ്ങൾ' },
  'admin.endTime': { en: 'End Time', ml: 'അവസാന സമയം' },
  'admin.avgRating': { en: 'Avg Rating', ml: 'ശരാശരി റേറ്റിംഗ്' },
  'admin.avgCompletion': { en: 'Avg Completion', ml: 'ശരാശരി പൂർത്തീകരണ സമയം' },
  'admin.onTimeRate': { en: 'On-Time Rate', ml: 'സമയബന്ധിത നിരക്ക്' },
  'admin.staffPerformance': {
    en: 'Staff Performance (Manager Only)',
    ml: 'ജീവനക്കാരുടെ പ്രകടനം (മാനേജർക്ക് മാത്രം)',
  },
  'admin.centrePersonnel': { en: 'Centre Personnel & Operators', ml: 'കേന്ദ്ര ജീവനക്കാരും ഓപ്പറേറ്റർമാരും' },
  'admin.totalStaff': { en: 'Total Staff', ml: 'ആകെ ജീവനക്കാർ' },
  'admin.noStaffFound': { en: 'No staff found', ml: 'ജീവനക്കാരെ കണ്ടെത്തിയില്ല' },
  'admin.centreQueueTitle': { en: 'Centre Application Work Queue', ml: 'കേന്ദ്രത്തിലെ അപേക്ഷാ ക്യൂ' },
  'admin.refreshQueue': { en: 'Refresh Queue', ml: 'ക്യൂ പുതുക്കുക' },
  'admin.totalInCentre': { en: 'Total in Centre', ml: 'കേന്ദ്രത്തിൽ ആകെ' },
  'admin.centresAndStaff': { en: 'Centres & Staff', ml: 'കേന്ദ്രങ്ങളും ജീവനക്കാരും' },
  'admin.totalCentres': { en: 'Total Centres', ml: 'ആകെ കേന്ദ്രങ്ങൾ' },
  'admin.activeCentres': { en: 'Active Centres', ml: 'സജീവ കേന്ദ്രങ്ങൾ' },
  'admin.noCentresFound': { en: 'No centres found', ml: 'കേന്ദ്രങ്ങളൊന്നും കണ്ടെത്തിയില്ല' },
  'admin.manageEscalations': {
    en: 'Manage stale or unaccepted requests',
    ml: 'സ്വീകരിക്കാത്തതോ വൈകിയതോ ആയ അപേക്ഷകൾ കൈകാര്യം ചെയ്യുക',
  },
  'admin.noEscalations': { en: 'No active escalations', ml: 'സജീവ എസ്കലേഷനുകളൊന്നുമില്ല' },
  'admin.allProcessedOnTime': {
    en: 'All requests are being processed on time.',
    ml: 'എല്ലാ അപേക്ഷകളും സമയബന്ധിതമായി പ്രോസസ്സ് ചെയ്യുന്നുണ്ട്.',
  },
  'admin.selectOperator': { en: 'Select Operator...', ml: 'ജീവനക്കാരനെ തിരഞ്ഞെടുക്കുക...' },
  'admin.manageSchemes': { en: 'Manage Government Schemes', ml: 'സർക്കാർ പദ്ധതികൾ നിയന്ത്രിക്കുക' },
  'admin.manageEligibilityRules': {
    en: 'Manage Eligibility Rules',
    ml: 'യോഗ്യതാ നിയമങ്ങൾ നിയന്ത്രിക്കുക',
  },
  'admin.serviceCatalogue': { en: 'Service Catalogue', ml: 'സേവന കാറ്റലോഗ്' },
  'admin.totalServices': { en: 'Total Services', ml: 'ആകെ സേവനങ്ങൾ' },
  'admin.activeServices': { en: 'Active Services', ml: 'സജീവ സേവനങ്ങൾ' },
  'admin.averageFee': { en: 'Average Fee', ml: 'ശരാശരി ഫീസ്' },
  'admin.supportTickets': { en: 'Support Tickets', ml: 'സഹായ ടിക്കറ്റുകൾ' },
  'admin.manageSupportTickets': {
    en: 'Manage and respond to citizen support queries',
    ml: 'പൗരന്മാരുടെ സഹായ അഭ്യർത്ഥനകൾക്ക് മറുപടി നൽകുക',
  },
  'admin.noTicketsFound': { en: 'No tickets found.', ml: 'ടിക്കറ്റുകളൊന്നും കണ്ടെത്തിയില്ല.' },
  'admin.selectTicketToView': {
    en: 'Select a ticket from the list to view details',
    ml: 'വിശദാംശങ്ങൾ കാണാൻ പട്ടികയിൽ നിന്ന് ഒരു ടിക്കറ്റ് തിരഞ്ഞെടുക്കുക',
  },
  'admin.typeReply': { en: 'Type your reply...', ml: 'നിങ്ങളുടെ മറുപടി ടൈപ്പ് ചെയ്യുക...' },
  'admin.citizenRequests': { en: 'Citizen Requests', ml: 'പൗര അപേക്ഷകൾ' },
  'admin.akshayaCentres': { en: 'Akshaya Centres', ml: 'അക്ഷയ കേന്ദ്രങ്ങൾ' },
  'admin.pendingApprovals': { en: 'Pending Approvals', ml: 'അംഗീകാരം കാത്തിരിക്കുന്നവ' },
  'admin.activeSupportTickets': { en: 'Active Support Tickets', ml: 'സജീവ സഹായ ടിക്കറ്റുകൾ' },
  'admin.platformAnalytics': { en: 'Platform Analytics', ml: 'പ്ലാറ്റ്‌ഫോം വിശകലനം' },
  'admin.topRequestedServices': {
    en: 'Top Requested Services',
    ml: 'ഏറ്റവും കൂടുതൽ ആവശ്യപ്പെട്ട സേവനങ്ങൾ',
  },
  'admin.centrePerformance': { en: 'Centre Performance', ml: 'കേന്ദ്രങ്ങളുടെ പ്രകടനം' },
  'admin.noPendingAccountRequests': {
    en: 'No pending account requests',
    ml: 'തീർപ്പുകൽപ്പിക്കാത്ത അക്കൗണ്ട് അഭ്യർത്ഥനകളില്ല',
  },
  'admin.allRegistrationsProcessed': {
    en: 'All registrations have been processed.',
    ml: 'എല്ലാ രജിസ്ട്രേഷനുകളും പ്രോസസ്സ് ചെയ്തിട്ടുണ്ട്.',
  },
  'admin.applicantName': { en: 'Applicant Name', ml: 'അപേക്ഷകന്റെ പേര്' },
  'admin.email': { en: 'Email', ml: 'ഇമെയിൽ' },
  'admin.requestedRole': { en: 'Requested Role', ml: 'ആവശ്യപ്പെട്ട റോൾ' },
  'admin.centre': { en: 'Centre', ml: 'കേന്ദ്രം' },
  'admin.date': { en: 'Date', ml: 'തീയതി' },
  'admin.rejectAccountRequest': {
    en: 'Reject Account Request',
    ml: 'അക്കൗണ്ട് അഭ്യർത്ഥന നിരസിക്കുക',
  },
  'admin.onTimeSla': { en: 'On-Time SLA Completion: 96.2%', ml: 'സമയബന്ധിത SLA പൂർത്തീകരണം: 96.2%' },
  'admin.caseloadVsCapacity': {
    en: 'Current assigned request load vs capacity limits',
    ml: 'നിലവിലെ അപേക്ഷാ ഭാരം vs ശേഷി പരിധി',
  },
  'admin.activeOperators': { en: 'Active Operators:', ml: 'സജീവ ഓപ്പറേറ്റർമാർ:' },
  'admin.districtLabel': { en: 'District:', ml: 'ജില്ല:' },
  'admin.pinLabel': { en: 'PIN:', ml: 'പിൻ:' },
  'admin.statusLabel': { en: 'Status:', ml: 'നില:' },
  'admin.activeEKendra': { en: 'Active e-Kendra', ml: 'സജീവ ഇ-കേന്ദ്രം' },
  'admin.operatorApprovalsThisCentre': {
    en: 'Operator Onboarding Approvals (This Centre)',
    ml: 'ജീവനക്കാരുടെ അംഗീകാരങ്ങൾ (ഈ കേന്ദ്രം)',
  },
  'admin.onboardedKiosk': { en: 'Onboarded in this kiosk', ml: 'ഈ കേന്ദ്രത്തിൽ ചേർത്തവർ' },
  'admin.availableForIntake': { en: 'Available for Intake', ml: 'അപേക്ഷകൾ സ്വീകരിക്കാൻ തയ്യാർ' },
  'admin.takingRequests': { en: 'Taking citizen requests', ml: 'പൗര അപേക്ഷകൾ സ്വീകരിക്കുന്നു' },
  'admin.activeCaseload': { en: 'Active Caseload', ml: 'നിലവിലെ അപേക്ഷകൾ' },
  'admin.assignedProcessing': { en: 'Assigned requests processing', ml: 'പ്രോസസ്സ് ചെയ്യുന്ന അപേക്ഷകൾ' },
  'admin.totalBandwidth': { en: 'Total Bandwidth', ml: 'ആകെ ശേഷി' },
  'admin.maxCapacity': { en: 'Max concurrent capacity', ml: 'പരമാവധി ഒരേസമയ ശേഷി' },
  'admin.loadingOperators': { en: 'Loading centre operators...', ml: 'കേന്ദ്ര ജീവനക്കാരെ ലോഡ് ചെയ്യുന്നു...' },
  'admin.operatorProfile': { en: 'Operator Profile', ml: 'ഓപ്പറേറ്റർ പ്രൊഫൈൽ' },
  'admin.accountStatus': { en: 'Account Status', ml: 'അക്കൗണ്ട് നില' },
  'admin.kioskAvailability': { en: 'Kiosk Availability', ml: 'കേന്ദ്ര ലഭ്യത' },
  'admin.workloadCapacity': { en: 'Workload / Capacity', ml: 'ജോലിഭാരം / ശേഷി' },
  'admin.onboardOperator': { en: 'Onboard Centre Operator', ml: 'കേന്ദ്ര ഓപ്പറേറ്ററെ ചേർക്കുക' },
  'admin.adjustBandwidth': { en: 'Adjust Operator Bandwidth', ml: 'ഓപ്പറേറ്റർ ശേഷി ക്രമീകരിക്കുക' },
  'admin.refreshStaff': { en: 'Refresh Staff List', ml: 'ജീവനക്കാരുടെ പട്ടിക പുതുക്കുക' },
  'admin.searchOperator': {
    en: 'Search by operator name or email...',
    ml: 'പേര് അല്ലെങ്കിൽ ഇമെയിൽ ഉപയോഗിച്ച് തിരയുക...',
  },
  'admin.toggleUserStatus': {
    en: 'Click to toggle user account status',
    ml: 'അക്കൗണ്ട് നില മാറ്റാൻ ക്ലിക്ക് ചെയ്യുക',
  },
  'admin.toggleIntake': {
    en: 'Click to toggle intake readiness',
    ml: 'അപേക്ഷ സ്വീകരണ നില മാറ്റാൻ ക്ലിക്ക് ചെയ്യുക',
  },
  'admin.min8Chars': { en: 'Minimum 8 characters', ml: 'കുറഞ്ഞത് 8 അക്ഷരങ്ങൾ' },
  'admin.allLifecycleStages': { en: 'All lifecycle stages', ml: 'എല്ലാ ഘട്ടങ്ങളും' },
  'admin.waitingTriage': { en: 'Waiting for triage', ml: 'പരിശോധനയ്ക്കായി കാത്തിരിക്കുന്നു' },
  'admin.underReviewProcessing': {
    en: 'Under review / processing',
    ml: 'പരിശോധനയിൽ / പ്രോസസ്സിംഗിൽ',
  },
  'admin.deliveredToCitizens': { en: 'Delivered to citizens', ml: 'പൗരന്മാർക്ക് നൽകി' },
  'admin.loadingApplications': { en: 'Loading centre applications...', ml: 'അപേക്ഷകൾ ലോഡ് ചെയ്യുന്നു...' },
  'admin.noApplicationsFound': { en: 'No applications found', ml: 'അപേക്ഷകളൊന്നും കണ്ടെത്തിയില്ല' },
  'admin.application': { en: 'Application', ml: 'അപേക്ഷ' },
  'admin.citizenRef': { en: 'Citizen Ref', ml: 'പൗര റഫറൻസ്' },
  'admin.reassignApplication': { en: 'Reassign Application', ml: 'അപേക്ഷ പുനർനിയോഗിക്കുക' },
  'admin.searchQueue': {
    en: 'Search by service name, request ID, or citizen ID...',
    ml: 'സേവനത്തിന്റെ പേര്, അപേക്ഷ ഐഡി, അല്ലെങ്കിൽ പൗര ഐഡി ഉപയോഗിച്ച് തിരയുക...',
  },
  'admin.enrolledKerala': { en: 'Enrolled across Kerala', ml: 'കേരളത്തിലുടനീളം രജിസ്റ്റർ ചെയ്തവ' },
  'admin.operationalTaking': {
    en: 'Operational & taking requests',
    ml: 'പ്രവർത്തനക്ഷമവും അപേക്ഷകൾ സ്വീകരിക്കുന്നതും',
  },
  'admin.suspendedInactive': { en: 'Suspended / Inactive', ml: 'താൽക്കാലികമായി നിർത്തിവച്ചവ' },
  'admin.tempOffline': { en: 'Temporarily offline', ml: 'താൽക്കാലികമായി ഓഫ്‌ലൈൻ' },
  'admin.districtsCovered': { en: 'Districts Covered', ml: 'ഉൾപ്പെട്ട ജില്ലകൾ' },
  'admin.regionalFootprint': { en: 'Regional operational footprint', ml: 'പ്രാദേശിക പ്രവർത്തന വ്യാപ്തി' },
  'admin.loadingCentres': { en: 'Loading Akshaya centres...', ml: 'അക്ഷയ കേന്ദ്രങ്ങൾ ലോഡ് ചെയ്യുന്നു...' },
  'admin.centreInfo': { en: 'Centre Info', ml: 'കേന്ദ്ര വിവരങ്ങൾ' },
  'admin.districtLocality': { en: 'District & Locality', ml: 'ജില്ലയും സ്ഥലവും' },
  'admin.addressPin': { en: 'Address & PIN', ml: 'വിലാസവും പിൻകോഡും' },
  'admin.registerCentre': { en: 'Register Akshaya Centre', ml: 'അക്ഷയ കേന്ദ്രം രജിസ്റ്റർ ചെയ്യുക' },
  'admin.onboardPersonnel': { en: 'Onboard Centre Personnel', ml: 'കേന്ദ്ര ജീവനക്കാരെ ചേർക്കുക' },
  'admin.centreOperator': { en: 'Centre Operator', ml: 'കേന്ദ്ര ഓപ്പറേറ്റർ' },
  'admin.centreAdmin': { en: 'Centre Admin', ml: 'കേന്ദ്ര അഡ്മിൻ' },
  'admin.refreshCentres': { en: 'Refresh Centre List', ml: 'കേന്ദ്രങ്ങളുടെ പട്ടിക പുതുക്കുക' },
  'admin.searchCentres': {
    en: 'Search by centre name, code, locality, or PIN...',
    ml: 'കേന്ദ്രത്തിന്റെ പേര്, കോഡ്, സ്ഥലം, പിൻ എന്നിവ ഉപയോഗിച്ച് തിരയുക...',
  },
  'admin.toggleOperational': {
    en: 'Click to toggle operational status',
    ml: 'പ്രവർത്തന നില മാറ്റാൻ ക്ലിക്ക് ചെയ്യുക',
  },
  'admin.staffAccountRequests': {
    en: 'Centre Staff Account Requests',
    ml: 'കേന്ദ്ര ജീവനക്കാരുടെ അക്കൗണ്ട് അഭ്യർത്ഥനകൾ',
  },
  'admin.employeeId': { en: 'Employee ID', ml: 'ജീവനക്കാരന്റെ ഐഡി' },
  'admin.schemeTitleEn': { en: 'Scheme Title (EN)', ml: 'പദ്ധതിയുടെ പേര് (EN)' },
  'admin.department': { en: 'Department', ml: 'വകുപ്പ്' },
  'admin.category': { en: 'Category', ml: 'വിഭാഗം' },
  'admin.officialSourceUrl': { en: 'Official Source URL', ml: 'ഔദ്യോഗിക വെബ്‌സൈറ്റ് വിലാസം' },
  'admin.descriptionEn': { en: 'Description (EN)', ml: 'വിവരണം (EN)' },
  'admin.ruleKeyPlaceholder': { en: 'Key (e.g. annual_income)', ml: 'കീ (ഉദാ: annual_income)' },
  'admin.questionEn': { en: 'Question (EN)', ml: 'ചോദ്യം (EN)' },
  'admin.value': { en: 'Value', ml: 'മൂല്യം' },
  'admin.configuredEDistrict': { en: 'Configured in e-District', ml: 'ഇ-ഡിസ്ട്രിക്റ്റിൽ സജ്ജീകരിച്ചവ' },
  'admin.availableForCitizens': {
    en: 'Available for citizen requests',
    ml: 'പൗര അപേക്ഷകൾക്ക് ലഭ്യമാണ്',
  },
  'admin.standardBaseCharge': {
    en: 'Standard government base charge',
    ml: 'സാധാരണ സർക്കാർ അടിസ്ഥാന ഫീസ്',
  },
  'admin.serviceModes': { en: 'Service Modes', ml: 'സേവന രീതികൾ' },
  'admin.threeModes': { en: '3 Modes', ml: '3 രീതികൾ' },
  'admin.modesSubtitle': {
    en: 'Fully Digital, Hybrid & Visit',
    ml: 'പൂർണ്ണ ഡിജിറ്റൽ, ഹൈബ്രിഡ് & നേരിട്ടുള്ള സന്ദർശനം',
  },
  'admin.allDeliveryModes': { en: 'All Delivery Modes', ml: 'എല്ലാ സേവന രീതികളും' },
  'admin.fullyDigital': { en: 'Fully Digital', ml: 'പൂർണ്ണമായും ഡിജിറ്റൽ' },
  'admin.hybridService': { en: 'Hybrid Service', ml: 'ഹൈബ്രിഡ് സേവനം' },
  'admin.inPersonVisit': { en: 'In-Person Visit Required', ml: 'നേരിട്ടുള്ള സന്ദർശനം ആവശ്യമാണ്' },
  'admin.loadingServices': { en: 'Loading service catalogue...', ml: 'സേവന കാറ്റലോഗ് ലോഡ് ചെയ്യുന്നു...' },
  'admin.serviceNameCode': { en: 'Service Name & Code', ml: 'സേവനത്തിന്റെ പേരും കോഡും' },
  'admin.retention': { en: 'Retention', ml: 'സൂക്ഷിക്കേണ്ട കാലയളവ്' },
  'admin.addService': { en: 'Add e-Governance Service', ml: 'ഇ-ഗവേണൻസ് സേവനം ചേർക്കുക' },
  'admin.editServiceConfig': {
    en: 'Edit Service Configuration',
    ml: 'സേവന ക്രമീകരണം തിരുത്തുക',
  },
  'admin.refreshServices': { en: 'Refresh Services', ml: 'സേവനങ്ങൾ പുതുക്കുക' },
  'admin.searchServicesAdmin': {
    en: 'Search services by title, code (e.g. INC_CERT), or keywords...',
    ml: 'പേര്, കോഡ് (ഉദാ: INC_CERT), കീവേഡുകൾ എന്നിവ ഉപയോഗിച്ച് തിരയുക...',
  },
  'admin.toggleActiveStatus': {
    en: 'Click to toggle active status',
    ml: 'സജീവ നില മാറ്റാൻ ക്ലിക്ക് ചെയ്യുക',
  },
  'admin.noMessagesInTicket': {
    en: 'No messages in this ticket.',
    ml: 'ഈ ടിക്കറ്റിൽ സന്ദേശങ്ങളൊന്നുമില്ല.',
  },
  'admin.operationalInKerala': { en: 'Operational in Kerala', ml: 'കേരളത്തിൽ പ്രവർത്തനക്ഷമം' },
  'admin.staffManagerRegs': {
    en: 'Staff & Manager registrations',
    ml: 'ജീവനക്കാരുടെയും മാനേജർമാരുടെയും രജിസ്ട്രേഷനുകൾ',
  },
  'admin.citizenInquiries': { en: 'Citizen inquiries', ml: 'പൗര അന്വേഷണങ്ങൾ' },
  'admin.appVelocity': {
    en: 'Application Velocity & Fulfillment',
    ml: 'അപേക്ഷാ വേഗതയും പൂർത്തീകരണവും',
  },
  'admin.avgTurnaround': { en: 'Average Processing Turnaround:', ml: 'ശരാശരി പ്രോസസ്സിംഗ് സമയം:' },
  'admin.acrossKendras': { en: 'across Akshaya Kendras', ml: 'അക്ഷയ കേന്ദ്രങ്ങളിലുടനീളം' },
  'admin.serviceDemandMix': { en: 'Service Demand Mix', ml: 'സേവന ആവശ്യകത വിഭാഗങ്ങൾ' },
  'admin.configuredServices': { en: 'Configured Services:', ml: 'സജ്ജീകരിച്ച സേവനങ്ങൾ:' },
  'admin.districtLoadSla': {
    en: 'District-Wise Operational Load & SLA Compliance',
    ml: 'ജില്ലാ തല പ്രവർത്തന ഭാരവും SLA പാലനവും',
  },
  'admin.slaOnTime': { en: 'SLA On-Time', ml: 'SLA സമയബന്ധിതം' },
  'admin.liveAuditTrail': {
    en: 'Live Administrative Audit Trail',
    ml: 'തത്സമയ ഭരണപരമായ ഓഡിറ്റ് ട്രെയിൽ',
  },
  'admin.liveAuditDesc': {
    en: 'Real-time security and operational events logged across Kerala',
    ml: 'കേരളത്തിലുടനീളമുള്ള തത്സമയ സുരക്ഷാ, പ്രവർത്തന ഇവന്റുകൾ',
  },
  'admin.noServiceRequestsYet': {
    en: 'No service requests yet.',
    ml: 'ഇതുവരെ സേവന അപേക്ഷകളൊന്നുമില്ല.',
  },
  'admin.accountRequestsTitle': {
    en: 'Account Creation Requests (Staff & Centre Administrators)',
    ml: 'അക്കൗണ്ട് സൃഷ്ടിക്കൽ അഭ്യർത്ഥനകൾ (ജീവനക്കാരും കേന്ദ്ര അഡ്മിൻമാരും)',
  },
  'admin.loadingRequests': { en: 'Loading requests...', ml: 'അഭ്യർത്ഥനകൾ ലോഡ് ചെയ്യുന്നു...' },
  'admin.rejectReasonPlaceholder': {
    en: 'e.g. Centre already at staff capacity or unrecognized applicant',
    ml: 'ഉദാ: കേന്ദ്രത്തിൽ ജീവനക്കാരുടെ പരിധി പൂർത്തിയായി',
  },
  'workspace.sendGuidancePlaceholder': {
    en: 'Send guidance or clarification to citizen...',
    ml: 'പൗരന് നിർദ്ദേശമോ വിശദീകരണമോ അയയ്ക്കുക...',
  },
  'workspace.correctionDetailPlaceholder': {
    en: 'Detail the issue so the applicant can submit a valid version...',
    ml: 'അപേക്ഷകന് ശരിയായ രേഖ സമർപ്പിക്കാൻ കഴിയുന്ന തരത്തിൽ പ്രശ്നം വിവരിക്കുക...',
  },
  'workspace.visitReasonPlaceholder': {
    en: 'e.g. Biometric iris & fingerprint scan required by state portal.',
    ml: 'ഉദാ: സ്റ്റേറ്റ് പോർട്ടലിന് ബയോമെട്രിക് സ്കാൻ ആവശ്യമാണ്.',
  },
  'workspace.visitInstructionsPlaceholder': {
    en: 'Bring original documents and appointment confirmation...',
    ml: 'യഥാർത്ഥ രേഖകളും അപ്പോയിന്റ്മെന്റ് സ്ഥിരീകരണവും കൊണ്ടുവരിക...',
  },
  'workspace.unableReasonPlaceholder': {
    en: 'Applicant details mismatch with government database records...',
    ml: 'അപേക്ഷകന്റെ വിവരങ്ങൾ സർക്കാർ രേഖകളുമായി പൊരുത്തപ്പെടുന്നില്ല...',
  },
  'workspace.remarksPlaceholder': {
    en: 'Additional remarks or internal notes...',
    ml: 'കൂടുതൽ കുറിപ്പുകൾ...',
  },
  'about.readyExplore': {
    en: 'Ready to explore services?',
    ml: 'സേവനങ്ങൾ പരിശോധിക്കാൻ തയ്യാറാണോ?',
  },
  'about.browseOrTrack': {
    en: 'Browse our full catalogue of services or track an existing request.',
    ml: 'ഞങ്ങളുടെ സേവന കാറ്റലോഗ് കാണുക അല്ലെങ്കിൽ നിലവിലെ അപേക്ഷ ട്രാക്ക് ചെയ്യുക.',
  },
  'landing.servicesCompanion': { en: 'Services Companion', ml: 'സേവന സഹായി' },
  'landing.exploreServices': { en: 'Explore Services', ml: 'സേവനങ്ങൾ കാണുക' },
  'landing.findAService': { en: 'Find a Service', ml: 'ഒരു സേവനം കണ്ടെത്തുക' },
  'landing.browseAtCentres': {
    en: 'Browse services available at Akshaya centres',
    ml: 'അക്ഷയ കേന്ദ്രങ്ങളിൽ ലഭ്യമായ സേവനങ്ങൾ പരിശോധിക്കുക',
  },
  'landing.submitRequest': { en: 'Submit Request', ml: 'അപേക്ഷ സമർപ്പിക്കുക' },
  'landing.provideDetailsDocs': {
    en: 'Provide required details and documents',
    ml: 'ആവശ്യമായ വിവരങ്ങളും രേഖകളും നൽകുക',
  },
  'landing.trackProgress': { en: 'Track Progress', ml: 'പുരോഗതി ട്രാക്ക് ചെയ്യുക' },
  'landing.stayUpdatedRealtime': {
    en: 'Stay updated in real-time',
    ml: 'തത്സമയം വിവരങ്ങൾ അറിയുക',
  },
  'landing.getItDone': { en: 'Get It Done', ml: 'സേവനം ലഭ്യമാക്കുക' },
  'landing.receiveFromCentre': {
    en: 'Receive your service from Akshaya centre',
    ml: 'അക്ഷയ കേന്ദ്രത്തിൽ നിന്ന് നിങ്ങളുടെ സേവനം സ്വീകരിക്കുക',
  },
  'landing.popularServices': { en: 'Popular Services', ml: 'ജനപ്രിയ സേവനങ്ങൾ' },
  'landing.quickAccessCommon': {
    en: 'Quick access to commonly used Akshaya services.',
    ml: 'പൊതുവായി ഉപയോഗിക്കുന്ന അക്ഷയ സേവനങ്ങളിലേക്കുള്ള വേഗത്തിലുള്ള പ്രവേശനം.',
  },
  'landing.howItWorksTitle': { en: 'How SAHAYA Works', ml: 'സഹായ എങ്ങനെ പ്രവർത്തിക്കുന്നു' },
  'landing.howItWorksDesc': {
    en: 'A transparent, four-step digital workflow connecting you with your local Akshaya Centre.',
    ml: 'നിങ്ങളെ അടുത്തുള്ള അക്ഷയ കേന്ദ്രവുമായി ബന്ധിപ്പിക്കുന്ന സുതാര്യമായ നാല് ഘട്ട ഡിജിറ്റൽ പ്രക്രിയ.',
  },
  'landing.certifiedNetwork': { en: 'Certified Centre Network', ml: 'അംഗീകൃത കേന്ദ്ര ശൃംഖല' },
  'landing.certifiedNetworkDesc': {
    en: 'Official operator verification & department coordination',
    ml: 'ഔദ്യോഗിക ഓപ്പറേറ്റർ പരിശോധനയും വകുപ്പ് ഏകോപനവും',
  },
  'landing.encryptedStorageDesc': {
    en: 'Encrypted file storage and strict data confidentiality',
    ml: 'എൻക്രിപ്റ്റ് ചെയ്ത ഫയൽ സംഭരണവും കർശനമായ ഡാറ്റാ രഹസ്യസ്വഭാവവും',
  },
  'landing.liveStatusTracking': { en: 'Live Status Tracking', ml: 'തത്സമയ സ്റ്റാറ്റസ് ട്രാക്കിംഗ്' },
  'landing.liveStatusDesc': {
    en: 'Transparent audit trail from draft to final approval',
    ml: 'കരട് മുതൽ അന്തിമ അനുമതി വരെയുള്ള സുതാര്യമായ ഓഡിറ്റ് ട്രെയിൽ',
  },
  'landing.officialDelivery': { en: 'Official Delivery', ml: 'ഔദ്യോഗിക വിതരണം' },
  'landing.officialDeliveryDesc': {
    en: 'Direct download of authentic government certificates',
    ml: 'ആധികാരിക സർക്കാർ സർട്ടിഫിക്കറ്റുകളുടെ നേരിട്ടുള്ള ഡൗൺലോഡ്',
  },
  'landing.companionAlt': {
    en: 'SAHAYA Government Services Companion',
    ml: 'സഹായ സർക്കാർ സേവന സഹായി',
  },
  'public.serviceLabel': { en: 'Service:', ml: 'സേവനം:' },
  'public.issuedAtLabel': { en: 'Issued At:', ml: 'നൽകിയ തീയതി:' },
  'public.verifyPlaceholder': {
    en: 'Enter verification code (e.g. VRF-...)',
    ml: 'പരിശോധനാ കോഡ് നൽകുക (ഉദാ: VRF-...)',
  },
  'nav.serviceAssistance': { en: 'Service Assistance', ml: 'സേവന സഹായം' },
  'nav.toggleLanguage': { en: 'Toggle language', ml: 'ഭാഷ മാറ്റുക' },
  'admin.modeADesc': {
    en: 'Fully Digital (Online Processing)',
    ml: 'പൂർണ്ണമായും ഡിജിറ്റൽ (ഓൺലൈൻ പ്രോസസ്സിംഗ്)',
  },
  'admin.modeBDesc': {
    en: 'Hybrid (Online & Verification)',
    ml: 'ഹൈബ്രിഡ് (ഓൺലൈനും പരിശോധനയും)',
  },
  'admin.modeCDesc': {
    en: 'In-Person (Physical Visit Required)',
    ml: 'നേരിട്ടുള്ള സന്ദർശനം (സന്ദർശനം ആവശ്യമാണ്)',
  },
  'admin.typeADesc': {
    en: 'Type A: Fully Digital • Online Processing',
    ml: 'വിഭാഗം A: പൂർണ്ണമായും ഡിജിറ്റൽ • ഓൺലൈൻ പ്രോസസ്സിംഗ്',
  },
  'admin.typeBDesc': {
    en: 'Type B: Hybrid • Online & Verification',
    ml: 'വിഭാഗം B: ഹൈബ്രിഡ് • ഓൺലൈനും പരിശോധനയും',
  },
  'admin.typeCDesc': {
    en: 'Type C: In-Person • Physical Visit Required',
    ml: 'വിഭാഗം C: നേരിട്ടുള്ള സന്ദർശനം • സന്ദർശനം ആവശ്യമാണ്',
  },
  'admin.volumeThisWeek': {
    en: '+14.8% volume this week',
    ml: 'ഈ ആഴ്ച +14.8% വർദ്ധനവ്',
  },

  // Stable backend error codes
  'err.code.AUTH_INVALID_CREDENTIALS': {
    en: 'Invalid email or password',
    ml: 'തെറ്റായ ഇമെയിൽ അല്ലെങ്കിൽ പാസ്‌വേഡ്',
  },
  'err.code.AUTH_INACTIVE_USER': {
    en: 'Your account is inactive or pending approval.',
    ml: 'നിങ്ങളുടെ അക്കൗണ്ട് സജീവമല്ല അല്ലെങ്കിൽ അംഗീകാരത്തിനായി കാത്തിരിക്കുന്നു.',
  },
  'err.code.VALIDATION_ERROR': {
    en: 'Please check the highlighted fields and try again.',
    ml: 'ദയവായി നൽകിയ വിവരങ്ങൾ പരിശോധിച്ച് വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.code.UNAUTHORIZED': {
    en: 'Please sign in to continue.',
    ml: 'തുടരുന്നതിന് ദയവായി സൈൻ ഇൻ ചെയ്യുക.',
  },
  'err.code.FORBIDDEN': {
    en: 'You do not have permission to perform this action.',
    ml: 'ഈ നടപടി ചെയ്യാൻ നിങ്ങൾക്ക് അനുമതിയില്ല.',
  },
  'err.code.NOT_FOUND': {
    en: 'The requested record could not be found.',
    ml: 'ആവശ്യപ്പെട്ട വിവരം കണ്ടെത്താനായില്ല.',
  },
  'err.code.CONFLICT': {
    en: 'This action conflicts with the current state or an existing record.',
    ml: 'നിലവിലെ അവസ്ഥയുമായോ രേഖയുമായോ ഈ നടപടി പൊരുത്തപ്പെടുന്നില്ല.',
  },
  'err.code.RATE_LIMITED': {
    en: 'Too many requests. Please wait a moment and try again.',
    ml: 'കൂടുതൽ അഭ്യർത്ഥനകൾ അയച്ചു. അല്പസമയത്തിന് ശേഷം വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.code.BAD_REQUEST': {
    en: 'Invalid request. Please check your input.',
    ml: 'അസാധുവായ അഭ്യർത്ഥന. ദയവായി വിവരങ്ങൾ പരിശോധിക്കുക.',
  },
  'err.code.BAD_GATEWAY': {
    en: 'External service is temporarily unavailable. Please try again.',
    ml: 'ബാഹ്യ സേവനം താൽക്കാലികമായി ലഭ്യമല്ല. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.code.INTERNAL_ERROR': {
    en: 'A server error occurred. Please try again later.',
    ml: 'സെർവറിൽ പിശക് സംഭവിച്ചു. പിന്നീട് വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.code.EMP_MAX_CAPACITY': {
    en: 'Employee is currently at maximum active request capacity.',
    ml: 'ജീവനക്കാരൻ നിലവിൽ പരമാവധി അപേക്ഷാ ശേഷിയിൽ എത്തിയിരിക്കുന്നു.',
  },
  'err.code.VISIT_POSTPONE_LIMIT': {
    en: 'Maximum postponement limit reached for this visit.',
    ml: 'ഈ സന്ദർശനത്തിനുള്ള പരമാവധി മാറ്റിവെക്കൽ പരിധി എത്തിയിരിക്കുന്നു.',
  },
  'err.code.TRACKING_NOT_FOUND': {
    en: 'Tracking code not found.',
    ml: 'ട്രാക്കിംഗ് കോഡ് കണ്ടെത്തിയില്ല.',
  },
  'err.code.VERIFY_NOT_FOUND': {
    en: 'Verification code not found.',
    ml: 'പരിശോധനാ കോഡ് കണ്ടെത്തിയില്ല.',
  },
  'err.code.EMAIL_ALREADY_REGISTERED': {
    en: 'This email address is already registered.',
    ml: 'ഈ ഇമെയിൽ വിലാസം ഇതിനകം രജിസ്റ്റർ ചെയ്തിട്ടുണ്ട്.',
  },

  // Remaining UI error fallbacks
  'err.unexpectedRetry': {
    en: 'An unexpected error occurred. Please try again.',
    ml: 'അപ്രതീക്ഷിതമായ ഒരു പിശക് സംഭവിച്ചു. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.approveAccountFailed': {
    en: 'Failed to approve account request.',
    ml: 'അക്കൗണ്ട് അഭ്യർത്ഥന അംഗീകരിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.rejectAccountFailed': {
    en: 'Failed to reject account request.',
    ml: 'അക്കൗണ്ട് അഭ്യർത്ഥന നിരസിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.submitOtpFailed': {
    en: 'Failed to submit OTP. Please try again.',
    ml: 'OTP സമർപ്പിക്കുന്നതിൽ പരാജയപ്പെട്ടു. വീണ്ടും ശ്രമിക്കുക.',
  },
  'err.chatUnavailable': {
    en: 'Chat is not available for this request.',
    ml: 'ഈ അപേക്ഷയ്ക്ക് ചാറ്റ് ലഭ്യമല്ല.',
  },
  'err.loadMessagesFailed': {
    en: 'Failed to load messages.',
    ml: 'സന്ദേശങ്ങൾ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.updateProfileFailed': {
    en: 'Failed to update profile',
    ml: 'പ്രൊഫൈൽ പുതുക്കുന്നതിൽ പരാജയപ്പെട്ടു',
  },
  'err.saveSlotSettingsFailed': {
    en: 'Failed to save slot settings.',
    ml: 'സ്ലോട്ട് ക്രമീകരണങ്ങൾ സംരക്ഷിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.fetchStaffFailed': {
    en: 'Failed to fetch centre staff directory.',
    ml: 'കേന്ദ്ര ജീവനക്കാരുടെ പട്ടിക ലഭ്യമാക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.updateAccountStatusFailed': {
    en: 'Failed to update account status.',
    ml: 'അക്കൗണ്ട് നില പുതുക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.updateAvailabilityFailed': {
    en: 'Failed to update availability.',
    ml: 'ലഭ്യത പുതുക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.onboardOperatorFailed': {
    en: 'Failed to onboard operator.',
    ml: 'ഓപ്പറേറ്ററെ ചേർക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.updateCapacityFailed': {
    en: 'Failed to update operator capacity.',
    ml: 'ഓപ്പറേറ്റർ ശേഷി പുതുക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.loadCentreQueueFailed': {
    en: 'Failed to load centre work queue.',
    ml: 'കേന്ദ്രത്തിലെ അപേക്ഷാ ക്യൂ ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.reassignFailed': {
    en: 'Failed to reassign application.',
    ml: 'അപേക്ഷ പുനർനിയോഗിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.fetchCentresFailed': {
    en: 'Failed to fetch Akshaya centres directory. Please check network connection.',
    ml: 'അക്ഷയ കേന്ദ്രങ്ങളുടെ പട്ടിക ലഭ്യമാക്കുന്നതിൽ പരാജയപ്പെട്ടു. നെറ്റ്‌വർക്ക് പരിശോധിക്കുക.',
  },
  'err.paymentVerifyFailed': {
    en: 'Payment verification failed.',
    ml: 'പേയ്‌മെന്റ് പരിശോധന പരാജയപ്പെട്ടു.',
  },
  'err.paymentFailedCancelled': {
    en: 'Payment failed or cancelled.',
    ml: 'പേയ്‌മെന്റ് പരാജയപ്പെട്ടു അല്ലെങ്കിൽ റദ്ദാക്കി.',
  },
  'err.initiatePaymentFailed': {
    en: 'Failed to initiate payment.',
    ml: 'പേയ്‌മെന്റ് ആരംഭിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.postponeSlotFailed': {
    en: 'Failed to postpone visit slot.',
    ml: 'സന്ദർശന സമയം മാറ്റിവെക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.submitRatingFailed': {
    en: 'Failed to submit rating.',
    ml: 'റേറ്റിംഗ് സമർപ്പിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.removePhotoFailed': {
    en: 'Failed to remove photo',
    ml: 'ഫോട്ടോ നീക്കം ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു',
  },
  'err.loadWorkspaceFailed': {
    en: 'Failed to load request workspace.',
    ml: 'അപേക്ഷാ വർക്ക്‌സ്‌പേസ് ലോഡ് ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.acceptReviewFailed': {
    en: 'Failed to accept and start review.',
    ml: 'അപേക്ഷ സ്വീകരിച്ച് പരിശോധന ആരംഭിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.approveAllDocsFailed': {
    en: 'Failed to approve all documents.',
    ml: 'എല്ലാ രേഖകളും അംഗീകരിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.markReadyFailed': {
    en: 'Failed to mark ready and start processing.',
    ml: 'പ്രോസസ്സിംഗിന് തയ്യാറായി അടയാളപ്പെടുത്തുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.requestOtpFailed': {
    en: 'Failed to request OTP.',
    ml: 'OTP അഭ്യർത്ഥിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.approveDocFailed': {
    en: 'Failed to approve document.',
    ml: 'രേഖ അംഗീകരിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.correctionReviewFailed': {
    en: 'Failed to submit correction review.',
    ml: 'തിരുത്തൽ അവലോകനം സമർപ്പിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.requireInteractionFailed': {
    en: 'Failed to require interaction.',
    ml: 'സന്ദർശനം ആവശ്യപ്പെടുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.allotSlotFailed': {
    en: 'Failed to allot visit slot.',
    ml: 'സന്ദർശന സ്ലോട്ട് അനുവദിക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.recordOutcomeFailed': {
    en: 'Failed to record interaction outcome.',
    ml: 'സന്ദർശന ഫലം രേഖപ്പെടുത്തുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.requestPaymentFailed': {
    en: 'Failed to request payment.',
    ml: 'പേയ്‌മെന്റ് ആവശ്യപ്പെടുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.completeRequestFailed': {
    en: 'Failed to complete request.',
    ml: 'അപേക്ഷ പൂർത്തിയാക്കുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'err.unableProceedFailed': {
    en: 'Failed to mark unable to proceed.',
    ml: 'മുന്നോട്ട് പോകാൻ കഴിയില്ലെന്ന് അടയാളപ്പെടുത്തുന്നതിൽ പരാജയപ്പെട്ടു.',
  },
  'server.wakingUp': {
    en: 'Server is waking up, retrying',
    ml: 'സെർവർ ഉണർന്നുകൊണ്ടിരിക്കുന്നു, വീണ്ടും ശ്രമിക്കുന്നു',
  },
};

export const VISIT_SLOT_TRANSLATIONS = TRANSLATIONS;

export function t(key: string, lang: SupportedLang = 'en'): string {
  return TRANSLATIONS[key]?.[lang] ?? key;
}

export function tVisit(key: string, lang: SupportedLang = 'en'): string {
  return t(key, lang);
}

const STATUS_TO_ERROR_KEY: Record<number, string> = {
  400: 'err.code.BAD_REQUEST',
  401: 'err.code.UNAUTHORIZED',
  403: 'err.code.FORBIDDEN',
  404: 'err.code.NOT_FOUND',
  409: 'err.code.CONFLICT',
  422: 'err.code.VALIDATION_ERROR',
  429: 'err.code.RATE_LIMITED',
  502: 'err.code.BAD_GATEWAY',
};

export function translateApiError(
  err: unknown,
  fallbackKey: string,
  lang: SupportedLang = 'en'
): string {
  const axiosErr = err as {
    response?: {
      status?: number;
      data?: { error_code?: string; detail?: unknown };
    };
  };
  const code = axiosErr?.response?.data?.error_code;
  if (code) {
    const codeKey = `err.code.${code}`;
    if (codeKey in TRANSLATIONS) {
      return t(codeKey, lang);
    }
  }
  const status = axiosErr?.response?.status;
  if (status && status in STATUS_TO_ERROR_KEY) {
    return t(STATUS_TO_ERROR_KEY[status], lang);
  }
  if (status && status >= 500) {
    return t('err.code.INTERNAL_ERROR', lang);
  }
  if (lang === 'en') {
    const detail = axiosErr?.response?.data?.detail;
    if (typeof detail === 'string' && detail.trim()) {
      return detail;
    }
  }
  return t(fallbackKey, lang);
}
