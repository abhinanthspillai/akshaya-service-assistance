# SAHAYA Endpoint Permission Audit

Audit of all new and modified endpoints (plus core baseline verification).

| Endpoint | Method | Allowed Roles | Owner / Centre Scoping | Audit Result |
| --- | --- | --- | --- | --- |
| `/api/v1/centres/{centre_id}/slot-settings` | `GET` | Any authenticated | Centre existence checked | PASS |
| `/api/v1/centres/{centre_id}/slot-settings` | `PUT` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` (`403`) | PASS |
| `/api/v1/centres/{centre_id}/visit-slots` | `GET` | `centre_employee`, `centre_administrator`, `system_administrator` | Same-centre enforced; citizens & other centres denied (`403`) | FIXED & PASS |
| `/api/v1/centres/{centre_id}/scorecard` | `GET` | Any authenticated | `staff_metrics` restricted to same-centre `centre_administrator` or `system_administrator` | PASS |
| `/api/v1/requests/{id}/interactions/allot-slot` | `POST` | `centre_employee`, `centre_administrator` | Same-centre + active assignment (employee) / same-centre (admin) | PASS |
| `/api/v1/requests/{id}/interactions/{iid}/postpone` | `POST` | `citizen` | Request owner only (`403` otherwise); 4th attempt blocked (`409`) | PASS |
| `/api/v1/requests/{id}/interactions/{iid}/manager-decision` | `POST` | `centre_administrator` | Same-centre only (`403` otherwise) | PASS |
| `/api/v1/analytics/centre` | `GET` | `centre_administrator`, `system_administrator` | Scoped to admin's own `centre_id`; cross-centre returns `403` | PASS |
| `/api/v1/analytics/platform` | `GET` | `system_administrator` | `403` for citizen, employee, centre_admin | PASS |
| `/api/v1/analytics/reminders/run` | `POST` | `system_administrator` | `403` for all other roles; idempotent daily | PASS |
| `/api/v1/family-members/*` | `GET/POST/PATCH/DELETE` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/other citizens) | PASS |
| `/api/v1/vault/documents*` | `GET/POST/DELETE` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/other citizens) | PASS |
| `/api/v1/requests/{id}/documents/attach-from-vault` | `POST` | `citizen` | Request owner + vault doc owner enforced (`403` otherwise) | PASS |
| `/api/v1/schemes/*` | `GET` | Public | Active only; `is_demo=False` by default | PASS |
| `/api/v1/eligibility/*` | `GET/POST` | Public | Read-only rule evaluation, guidance only | PASS |
| `/api/v1/admin/schemes*` | `GET/POST/PATCH/DELETE` | `system_administrator` | `403` for all other roles; audit-logged | PASS |
| `/api/v1/admin/eligibility-rules*` | `GET/POST/PATCH/DELETE` | `system_administrator` | `403` for all other roles; audit-logged | PASS |
| `/api/v1/public/track/{tracking_code}` | `GET` | Public (rate-limited 30/min) | Returns service, status, dates only; zero PII | PASS |
| `/api/v1/public/verify/{code}` & `/qr` | `GET` | Public (rate-limited 30/min) | Returns issuance confirmation, SHA-256, disclaimer; zero PII | PASS |
| `/api/v1/requests/{id}/output/certificate` | `POST` | `centre_employee` | Active assignment + same-centre enforced | PASS |
| `/api/v1/requests/{id}/output/certificate` | `GET` | Request participants | `_verify_request_access` enforced | PASS |
| `/api/v1/requests/{id}/rating` | `POST` | `citizen` | Request owner only, `COMPLETED`/`CLOSED` only, max 1 rating | PASS |
| `/api/v1/requests/{id}/rating` | `GET` | Request participants | `_verify_request_access` enforced | PASS |
