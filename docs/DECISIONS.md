# DECISIONS

## Approved baseline decisions
- One MCA project split into Phase 1 core and Phase 2 extension.
- Four roles: Citizen, Centre Employee, Centre Administrator, System Administrator.
- Service Type A/B/C classification based on citizen-centre interaction.
- Approved 15-state request vocabulary.
- Client-server architecture.
- React + TypeScript frontend.
- FastAPI + Python backend.
- PostgreSQL relational database.
- SQLAlchemy 2.x + Alembic + Psycopg 3.
- Backend-authoritative business logic and authorization.
- REST-style business-action endpoints.
- Secure persistent file storage separate from relational metadata.
- Batch 1 contains the frozen 11 normalized tables listed in DATABASE.md.
- Phase 1 aims for complete reliable core workflow; Phase 2 extends rather than rebuilds.

## Implementation-completion decisions
These close previously unspecified implementation details without changing the approved domain model:
- Public registration creates Citizen accounts only.
- Centre Employee accounts are provisioned by same-centre Centre Administrator or System Administrator.
- Centre Administrator accounts are provisioned by System Administrator.
- Initial System Administrator is created through secure bootstrap tooling.
- API base path is /api/v1.
- Error responses use one stable machine-readable envelope.
- Request lifecycle changes use explicit action endpoints rather than arbitrary client status PATCH.
- UTC-aware timestamps are mandatory.
- Historical requests snapshot service type/name/applicable fee.
- Any later change to these that materially alters security, data model, workflow, roles or architecture is Level 3.

## Temporary development / evaluation decisions
### Employee Registration Stopgap & Approval Guard
To enable end-to-end evaluation of employee workflows prior to dedicated centre-admin invitation portals:
- `POST /api/v1/auth/register` allows selecting `role="centre_employee"` with a validated `centre_id`.
- Accounts registered this way default to `approval_status="PENDING_APPROVAL"`.
- All employee request processing and queue endpoints strictly guard against pending status, returning `403 Forbidden` (`Account pending approval by centre`).
- Approval can be granted using `backend/approve_employee.py` or by centre/system administrators.
- Admin-provisioned employees via staff administration remain `approval_status="APPROVED"` immediately.
- Frontend renders a dedicated `PendingApproval` barrier screen until approval is active.

### Employee Dashboard UX Enhancements
- To reduce clicks in the employee workflow, clicking a request row automatically triggers `Accept` (if `WAITING_FOR_CENTRE`) and `Start Document Review` transitions before opening the workspace.
- Replaced document downloads with an inline file viewer (`iframe` or `img`) for PDFs and images to save processing time.
- Added a `photo_url` field to `employee_profiles` and an `Avatar` component for employees to upload a profile photo.

### OTP Relay Workflow (No Per-Service Flag)
- Government portals send an OTP directly to the citizen's phone, which staff need to proceed on the portal. SAHAYA does not generate or send the OTP; it only relays it from citizen to staff.
- There is NO per-service flag and NO admin setting. The "Request OTP" action is universally available across all services while the request is in the `PROCESSING` state.
- OTP requests do not introduce a new top-level request status; "Awaiting OTP" is modeled as a sub-state inside `PROCESSING`.
- Security & Expiry: Stored code is never returned to the citizen, never logged, and cleared immediately upon resolution (`USED` or `FAILED`) or lazy expiry (5-minute TTL). After 3 consecutive `FAILED` attempts on a request, further OTP requests are blocked.

## Expansion Stage 1 Decisions
### Visit Slot Allotment, Postponement & Cancellation (Section 10 Alignment)
- Existing request states `INTERACTION_REQUIRED` and `INTERACTION_SCHEDULED` are preserved.
- **Staff-allotted 1-to-1 slots**: When a request is `INTERACTION_REQUIRED`, `centre_employee` or `centre_administrator` of that centre allots a slot (`POST /api/v1/requests/{id}/interactions/allot-slot`) with date, start time, and attending staff member (`capacity = 1`, unique constraint preventing double-booking the same staff member at the same time). This transitions the request to `INTERACTION_SCHEDULED` and sends a critical notification to the citizen.
- **Manager slot settings**: Each centre's `centre_administrator` configures working days, working hours, and slot length (default 15 minutes, Mon–Sat 09:30–17:00) via `GET/PUT /api/v1/centres/{id}/slot-settings`. Allotments outside these settings are rejected (`422`).
- **Postponement**: Citizens cannot pick slots. Citizens may postpone a scheduled visit up to **3 times** (`postpone_count` 1, 2, 3); the **4th attempt is blocked** (`409 Conflict`). Each postponement releases the slot and transitions `INTERACTION_SCHEDULED` -> `INTERACTION_REQUIRED` for staff to allot a new slot.
- **Attended / Missed**: Staff mark the visit `COMPLETED` (`UNDER_REVIEW`, allowing completion) or `MISSED` (counts as 1 postponement and returns to `INTERACTION_REQUIRED`). After reaching 3 postponements, a missed slot escalates to the **Centre Manager** (`centre_administrator`), who decides to **reschedule** (allot a new slot) or **cancel** (treated as citizen cancellation at stage 3 `READY_FOR_VISIT` under section 6.4 retention/refund rules).


