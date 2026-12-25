# SAHAYA Expansion Specification (Non-ML Modules)

This specification defines the 6-stage non-ML expansion of **SAHAYA** (Akshaya Service Assistance Platform).
All modules extend the existing FastAPI + SQLAlchemy 2.x + Alembic + PostgreSQL backend and React + TypeScript + Vite frontend.
No ML/AI runtime features are included; all logic is rule-based.

---

## Codebase vs. Spec Differences
- **Backend stack**: The codebase uses Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.x, Alembic, Psycopg 3, PostgreSQL, Argon2 (`pwdlib`), and JWT bearer tokens.
- **Roles**: Exactly 4 roles exist (`citizen`, `centre_employee`, `centre_admin`, `system_admin`).
- **Request states**: Preserved as defined in `docs/PROJECT_SPEC.md` section 5.

---

## Stage 1: Finish the Core & Deploy

### 1.1 Visit Slots (Section 10)
- **Data Model**: `centre_visit_slots` (centre_id, slot_date, start_time, end_time, capacity, booked_count, is_active), `request_interactions` extended with `slot_id`, `postpone_count`, `status` (`SCHEDULED`, `COMPLETED`, `MISSED`, `CANCELLED`).
- **Rules**:
  - Citizens book available slots for `INTERACTION_REQUIRED` requests.
  - Postponement increments `postpone_count`. On the **3rd postponement** (interim default from section 19, recorded in `docs/DECISIONS.md`), the system automatically transitions the request to `CANCELLED` (or flags for cancellation per interim default) and releases the slot.
- **Endpoints**:
  - `GET /api/v1/centres/{centre_id}/visit-slots` (public/authenticated)
  - `POST /api/v1/centres/{centre_id}/visit-slots` (`centre_admin`, `system_admin`)
  - `POST /api/v1/requests/{request_id}/interactions/book-slot` (`citizen` owner)
  - `POST /api/v1/requests/{request_id}/interactions/{interaction_id}/postpone` (`citizen` owner)
- **Screens**: Centre Admin slot management UI; Citizen slot picker & postpone modal.

### 1.2 Reports & Analytics (Section 15)
- **Endpoints**:
  - `GET /api/v1/analytics/centre` (`centre_admin` for own centre, `system_admin` with optional `centre_id`): request counts by status, average turnaround, active workload, SLA breaches.
  - `GET /api/v1/analytics/platform` (`system_admin` only): platform-wide request volume, centre comparison, service demand, escalation counts.
- **Screens**: Manager Centre Analytics dashboard; System Admin Platform Analytics dashboard.

### 1.3 Consistent Semantic Status Colours
- **Frontend**: Shared `src/utils/statusColors.ts` mapping every `RequestStatus` to consistent Tailwind badge classes across Citizen, Employee, Centre Admin, and System Admin dashboards.

### 1.4 Deployment
- Frontend on **Netlify**, Backend on **Render**, Database & Private Storage on **Supabase**.

---

## Stage 2: Family Profiles & Document Vault

### 2.1 Family Profiles
- **Data Model**: `family_members` (`id`, `user_id`, `full_name`, `relationship`, `date_of_birth`, `gender`, `id_number_masked`, `created_at`).
- **Snapshot Rule**: `service_requests` stores `applicant_snapshot` (JSONB) when a request is created/submitted for a family member, so editing/deleting a family member never alters past requests.
- **Endpoints**: `GET/POST /api/v1/family-members`, `PATCH/DELETE /api/v1/family-members/{id}` (`citizen` owner only).

### 2.2 Private Document Vault
- **Data Model**: `vault_documents` (`id`, `user_id`, `family_member_id`, `document_type`, `file_path`, `file_size_bytes`, `mime_type`, `expiry_date`, `created_at`).
- **Rules**:
  - Per-user storage quota enforced on upload (e.g. 50 MB default, configurable).
  - Attaching a vault document to a request **copies** the file to request storage (`request_documents`). Deleting from the vault never affects past requests.
  - Staff (`centre_employee`, `centre_admin`) can **never** access `/api/v1/vault/*`; they only see `request_documents` attached to requests they are authorized to view.
- **Endpoints**: `GET/POST /api/v1/vault/documents`, `DELETE /api/v1/vault/documents/{id}`, `POST /api/v1/requests/{request_id}/documents/attach-from-vault`.

---

## Stage 3: Eligibility Checker & Scheme Discovery

### 3.1 Eligibility Checker
- **Data Model**: `eligibility_rules` (`id`, `service_id`, `scheme_id`, `question_key`, `question_text_en`, `question_text_ml`, `answer_type`, `rule_operator`, `expected_value`, `is_required`, `sort_order`).
- **Rules**:
  - Admin-defined questions and rule-based evaluation returning `likely_eligible`, `likely_not_eligible`, or `cannot_tell` with human-readable reasons.
  - **Guidance only**: never blocks a citizen from submitting a request.
- **Endpoints**: `GET/POST/PATCH/DELETE /api/v1/admin/eligibility-rules` (`system_admin`), `POST /api/v1/eligibility/check` (authenticated/public).

### 3.2 Scheme Directory
- **Data Model**: `schemes` (`id`, `title_en`, `title_ml`, `description_en`, `description_ml`, `department`, `category`, `official_source_url`, `last_verified_at`, `is_active`, `is_demo`).
- **Endpoints**: `GET /api/v1/schemes` (search & filter), `POST/PATCH/DELETE /api/v1/admin/schemes` (`system_admin`).
- **Screens**: Public/Citizen Scheme Directory + Eligibility Checker wizard; Admin Scheme & Rule manager.

---

## Stage 4: Public Tracking & Certificate Verification

### 4.1 Public Request Tracking
- **Data Model**: `service_requests.tracking_code` (unguessable 12+ char alphanumeric/UUID-derived token, indexed, unique).
- **Rules**:
  - Public endpoint `GET /api/v1/public/track/{tracking_code}` returns **only** `service_name`, `status`, `submitted_at`, `updated_at`, and `completed_at`. **No** names, phone numbers, documents, or personal data.
  - Rate-limited (e.g. 30 req/min per IP).

### 4.2 Certificate Verification & QR Code
- **Data Model**: `certificate_verifications` (`id`, `request_id`, `output_id`, `verification_code`, `file_sha256`, `issued_at`, `issued_by_centre_id`).
- **Rules**:
  - Every certificate uploaded via `completed_outputs` generates a SHA-256 hash and a `verification_code` + QR code.
  - Public endpoint `GET /api/v1/public/verify/{verification_code}` confirms whether the file/code was issued through SAHAYA and displays a clear disclaimer: *"This confirms issuance through SAHAYA and does not replace official government verification."*

---

## Stage 5: Reminders, Ratings & Scorecards

### 5.1 In-App Reminders
- **Data Model**: `reminder_logs` (`id`, `user_id`, `reminder_type`, `reference_id`, `sent_at`) with unique constraint on `(user_id, reminder_type, reference_id, reminder_date)` to prevent duplicates.
- **Rules**: Scheduled job (no emails, in-app `notifications` only) for upcoming visits, pending payments, pending citizen actions, and expiring vault documents/certificates.

### 5.2 Request Ratings
- **Data Model**: `request_ratings` (`id`, `request_id` unique, `citizen_id`, `centre_id`, `employee_id`, `rating` 1..5, `comment`, `created_at`).
- **Rules**: One rating per `COMPLETED`/`CLOSED` request, by the citizen owner only.

### 5.3 Centre Scorecards
- **Endpoints**: `GET /api/v1/centres/{centre_id}/scorecard` (public/citizen shows centre-level average rating, avg completion time, on-time rate, or `"not enough data"` below minimum threshold e.g. 5).
- **Staff Figures**: Individual employee metrics are visible **only** to that centre's `centre_admin` and `system_admin`.

---

## Stage 6: PWA & Malayalam Localization

### 6.1 PWA
- Web App Manifest + Service Worker with an offline fallback page.
- **Strict Cache Rule**: Never cache `/api/*` responses, private documents, or certificates.

### 6.2 Malayalam Localization
- Complete `en` and `ml` translation dictionaries across all existing and new screens, with a language toggle and an exported translation JSON/CSV for human review.
