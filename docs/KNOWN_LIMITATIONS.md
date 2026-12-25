# SAHAYA Known Limitations (Non-ML Expansion)

1. **In-Memory Public Rate Limiter**: The rate limiter for `/api/v1/public/track/*` and `/api/v1/public/verify/*` (30 requests/min per IP) is stored in-process memory. It works on a single Render instance; scaling to multiple backend workers would require moving counters to PostgreSQL or a shared store.
2. **External Reminder Scheduling**: `POST /api/v1/analytics/reminders/run` is idempotent per day, but requires an external scheduler (such as a Render Cron Job) to invoke it daily in production.
3. **Local Filesystem Storage vs. Supabase Storage**: Local development and tests write uploads to `FILE_STORAGE_PATH` (`./storage`). Production Render deployments should mount a persistent disk or configure Supabase Storage credentials (`SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_STORAGE_BUCKET`).
4. **Offline PWA Scope**: By design, the service worker (`/sw.js`) caches only static shell assets and `/offline.html`. Authenticated API calls, private vault documents, and certificates are never cached offline.
5. **Malayalam Translations**: All 93 UI translation keys are exported in [TRANSLATIONS_REVIEW.json](file:///c:/Users/abhin/Desktop/Akshaya%20MCA%20Project/docs/TRANSLATIONS_REVIEW.json) for human linguistic review; dynamic database content (e.g. service names) remains in the language entered by administrators.
