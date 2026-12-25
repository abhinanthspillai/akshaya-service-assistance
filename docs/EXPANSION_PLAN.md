# SAHAYA Expansion Plan

## Baseline Test Results (Pre-Expansion)
- **Frontend (`vitest`)**: 7 test files, 34 tests — **all 34 passed**.
- **Backend (`pytest`)**: 175 passed, 1 failed (`tests/api/test_razorpay.py::test_razorpay_order_creation_and_verification` returned `502 Bad Gateway`).

---

## Stages, Tasks, Migrations & Risks

### Stage 1: Finish the Core & Deploy
- **Tasks**:
  1. Record interim default for 3rd postponement cancellation in `docs/DECISIONS.md`.
  2. Add `centre_visit_slots` model/migration and slot booking/postponement endpoints + tests.
  3. Add Centre Analytics (`centre_admin`) and Platform Analytics (`system_admin`) endpoints + UI + permission tests.
  4. Standardize semantic status colours across all dashboards (`src/utils/statusColors.ts`).
  5. Prepare Netlify, Render, and Supabase deployment configs and step-by-step account setup guide.
- **Migrations**: `add_centre_visit_slots_and_interaction_postpone_count`.
- **Risks**: Timezone handling for visit slots (must use UTC in DB, IST display in UI); ensuring analytics queries are scoped by `centre_id` for `centre_admin`.

### Stage 2: Family Profiles & Document Vault
- **Tasks**:
  1. Add `family_members` and `vault_documents` models/migrations + `service_requests.applicant_snapshot`.
  2. Implement family member CRUD and vault upload/delete/attach-copy endpoints with per-user storage quota.
  3. Build Citizen Family & Vault UI and request-creation applicant/vault picker.
  4. Add permission tests verifying staff cannot access vault endpoints.
- **Migrations**: `add_family_members_and_document_vault`.
- **Risks**: File copy atomicity when attaching from vault to request; enforcing storage quota accurately.

### Stage 3: Eligibility Checker & Scheme Discovery
- **Tasks**:
  1. Add `schemes` and `eligibility_rules` models/migrations.
  2. Implement rule-based eligibility evaluator (`likely_eligible`, `likely_not_eligible`, `cannot_tell`) and Scheme Directory search/filter APIs.
  3. Build Citizen Scheme Directory + Eligibility Checker UI and System Admin management UI.
- **Migrations**: `add_schemes_and_eligibility_rules`.
- **Risks**: Keeping rule evaluation strictly deterministic and ensuring it never blocks request submission.

### Stage 4: Public Tracking & Certificate Verification
- **Tasks**:
  1. Add `tracking_code` to `service_requests` and `certificate_verifications` table/migration.
  2. Implement rate-limited public tracking endpoint (no PII) and QR/SHA-256 certificate verification endpoint.
  3. Build Public Tracking & Certificate Verification pages.
- **Migrations**: `add_public_tracking_and_certificate_verification`.
- **Risks**: Accidental PII leakage on public endpoints; rate-limiter configuration behind Render proxy.

### Stage 5: Reminders, Ratings & Scorecards
- **Tasks**:
  1. Add `reminder_logs` and `request_ratings` models/migrations.
  2. Implement idempotent scheduled reminder job (in-app notifications only).
  3. Implement citizen rating endpoint and centre/staff scorecard endpoints with minimum-count threshold.
  4. Build Rating modal and Scorecard UI (hiding staff figures from citizens/other centres).
- **Migrations**: `add_reminders_and_request_ratings`.
- **Risks**: Duplicate reminders if job runs twice; leaking staff-level metrics to unauthorized roles.

### Stage 6: PWA & Malayalam
- **Tasks**:
  1. Add PWA manifest, service worker, and offline fallback page (excluding `/api/*` and documents from cache).
  2. Complete English/Malayalam translation keys across all old and new screens + language toggle.
  3. Export translation strings for human review.
- **Migrations**: None.
- **Risks**: Service worker caching authenticated API responses or private files (mitigated by explicit network-only rules).
