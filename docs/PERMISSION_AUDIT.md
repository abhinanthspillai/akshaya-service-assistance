# SAHAYA Complete Endpoint Permission Audit (All 151 Endpoints)

| Method | Endpoint | Allowed Roles | Owner / Centre Scoping | Tested |
| --- | --- | --- | --- | --- |
| `GET` | `/api/v1/account-requests` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/account-requests/{target_user_id}/approve` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/account-requests/{target_user_id}/reject` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/admin/eligibility-rules` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `POST` | `/api/v1/admin/eligibility-rules` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `DELETE` | `/api/v1/admin/eligibility-rules/{rule_id}` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `PATCH` | `/api/v1/admin/eligibility-rules/{rule_id}` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/admin/schemes` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `POST` | `/api/v1/admin/schemes` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `DELETE` | `/api/v1/admin/schemes/{scheme_id}` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `PATCH` | `/api/v1/admin/schemes/{scheme_id}` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/analytics/centre` | `centre_administrator`, `system_administrator` | Own `centre_id` enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/analytics/platform` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `POST` | `/api/v1/analytics/reminders/run` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/audit/` | `centre_administrator`, `system_administrator` | Centre-scoped for `centre_administrator` | Yes |
| `POST` | `/api/v1/auth/forgot-password` | Public | None (public endpoint) | Yes |
| `POST` | `/api/v1/auth/login` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/auth/me` | Authenticated | Verified | Yes |
| `POST` | `/api/v1/auth/register` | Public | None (public endpoint) | Yes |
| `POST` | `/api/v1/auth/reset-password` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/centres/` | Public | None (public endpoint) | Yes |
| `POST` | `/api/v1/centres/` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `GET` | `/api/v1/centres/{centre_id}` | Any authenticated | Centre lookup | Yes |
| `PATCH` | `/api/v1/centres/{centre_id}` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `POST` | `/api/v1/centres/{centre_id}/administrators` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `GET` | `/api/v1/centres/{centre_id}/employees` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/centres/{centre_id}/employees` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `PATCH` | `/api/v1/centres/{centre_id}/employees/{employee_id}` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `GET` | `/api/v1/centres/{centre_id}/scorecard` | Any authenticated | `staff_metrics` restricted to same-centre manager or sysadmin | Yes |
| `GET` | `/api/v1/centres/{centre_id}/services` | Any authenticated | Centre services lookup | Yes |
| `POST` | `/api/v1/centres/{centre_id}/services` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `DELETE` | `/api/v1/centres/{centre_id}/services/{service_id}` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `PATCH` | `/api/v1/centres/{centre_id}/services/{service_id}` | `centre_administrator` (same centre) / `system_administrator` | Same-centre enforced | Yes |
| `GET` | `/api/v1/centres/{centre_id}/slot-settings` | Auth (`GET`) / `centre_administrator`, `system_administrator` (`PUT`) | Same-centre enforced on `PUT` | Yes |
| `PUT` | `/api/v1/centres/{centre_id}/slot-settings` | Auth (`GET`) / `centre_administrator`, `system_administrator` (`PUT`) | Same-centre enforced on `PUT` | Yes |
| `GET` | `/api/v1/centres/{centre_id}/visit-slots` | `centre_employee`, `centre_administrator`, `system_administrator` | Same-centre enforced; citizens & other centres `403` | Yes |
| `GET` | `/api/v1/conversations/` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `GET` | `/api/v1/conversations/request/{request_id}` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `GET` | `/api/v1/conversations/unread-count` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `GET` | `/api/v1/conversations/{conversation_id}/messages` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `POST` | `/api/v1/conversations/{conversation_id}/messages` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `POST` | `/api/v1/conversations/{conversation_id}/read` | Participant (`citizen` or assigned `centre_employee`) | Participant check enforced | Yes |
| `POST` | `/api/v1/eligibility/check` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/eligibility/questions` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/employees` | Authenticated | Verified | Yes |
| `GET` | `/api/v1/escalations` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/escalations/` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/escalations/detect` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/escalations/detect/` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/escalations/{escalation_id}/resolve` | `centre_administrator`, `system_administrator` | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/family-members/` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `POST` | `/api/v1/family-members/` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `DELETE` | `/api/v1/family-members/{member_id}` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `PATCH` | `/api/v1/family-members/{member_id}` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `GET` | `/api/v1/me/pending-otp` | Authenticated | Verified | Yes |
| `GET` | `/api/v1/notifications/` | Any authenticated | Owner `user_id` enforced | Yes |
| `POST` | `/api/v1/notifications/read-all` | Any authenticated | Owner `user_id` enforced | Yes |
| `POST` | `/api/v1/notifications/{notification_id}/read` | Any authenticated | Owner `user_id` enforced | Yes |
| `GET` | `/api/v1/public/track/{tracking_code}` | Public (rate-limited 30/min) | Zero PII returned | Yes |
| `GET` | `/api/v1/public/verify/{verification_code}` | Public (rate-limited 30/min) | Zero PII returned | Yes |
| `GET` | `/api/v1/public/verify/{verification_code}/qr` | Public (rate-limited 30/min) | Zero PII returned | Yes |
| `GET` | `/api/v1/requests/` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/dashboard/needs-attention` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/dashboard/recent-activity` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/dashboard/stats` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `DELETE` | `/api/v1/requests/{request_id}` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/accept` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/accept-and-start-review` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/cancel` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/citizen` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/close` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/complete` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/document-reviews` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/documents` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/documents` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/documents/approve-all` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/documents/attach-from-vault` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/documents/{document_id}/download` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/documents/{document_id}/review` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/history` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/interactions` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/interactions/allot-slot` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/interactions/{interaction_id}/manager-decision` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/interactions/{interaction_id}/outcome` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/interactions/{interaction_id}/postpone` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/mark-ready` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/mark-ready-and-start-processing` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/messages` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/messages` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/otp` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/otp/request` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/otp/resolve` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/otp/submit` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/output` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/output/certificate` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/output/certificate` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/payments` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/payments/{payment_id}/cancel` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/payments/{payment_id}/confirm` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/payments/{payment_id}/fail` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/payments/{payment_id}/razorpay-order` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/payments/{payment_id}/razorpay-verify` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/pre-validate` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/requests/{request_id}/rating` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/rating` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/reassign` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/request-payment` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/require-interaction` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/schedule-interaction` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/select-centre` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/start-processing` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/start-review` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/submit` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `POST` | `/api/v1/requests/{request_id}/unable-to-proceed` | Role & participant scoped (see `test_step1_verification.py` & `test_permission_audit.py`) | Owner `citizen_id` / active assignment / same-centre enforced | Yes |
| `GET` | `/api/v1/schemes/` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/schemes/{scheme_id}` | Public | None (public endpoint) | Yes |
| `GET` | `/api/v1/services/` | Any authenticated | Active catalogue lookup | Yes |
| `POST` | `/api/v1/services/` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/services/popular` | Any authenticated | Active catalogue lookup | Yes |
| `GET` | `/api/v1/services/{service_id}` | Any authenticated | Active catalogue lookup | Yes |
| `PATCH` | `/api/v1/services/{service_id}` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/services/{service_id}/centres` | Any authenticated | Active catalogue lookup | Yes |
| `PUT` | `/api/v1/services/{service_id}/document-requirements` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `PUT` | `/api/v1/services/{service_id}/interaction-requirements` | `system_administrator` | Role-checked (`CurrentUserSysAdmin`) | Yes |
| `GET` | `/api/v1/staff/account-requests` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/staff/account-requests/{target_user_id}/approve` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/staff/account-requests/{target_user_id}/reject` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/staff/centres/{centre_id}/administrators` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/staff/centres/{centre_id}/employees` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `POST` | `/api/v1/staff/centres/{centre_id}/employees` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `PATCH` | `/api/v1/staff/centres/{centre_id}/employees/{employee_id}` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/staff/employees` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `PATCH` | `/api/v1/staff/users/{user_id}/status` | `centre_administrator`, `system_administrator` (and `centre_employee` for `/staff/employees`) | Same-centre enforced for `centre_administrator` | Yes |
| `GET` | `/api/v1/tickets/` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `POST` | `/api/v1/tickets/` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `GET` | `/api/v1/tickets/{ticket_id}` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `GET` | `/api/v1/tickets/{ticket_id}/messages` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `POST` | `/api/v1/tickets/{ticket_id}/messages` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `POST` | `/api/v1/tickets/{ticket_id}/status` | Owner `citizen` or `centre_administrator` / `system_administrator` | Owner or admin role enforced | Yes |
| `PATCH` | `/api/v1/users/me` | Any authenticated | Self `current_user.id` enforced | Yes |
| `GET` | `/api/v1/users/me/pending-otp` | Any authenticated | Self `current_user.id` enforced | Yes |
| `DELETE` | `/api/v1/users/me/photo` | Any authenticated | Self `current_user.id` enforced | Yes |
| `POST` | `/api/v1/users/me/photo` | Any authenticated | Self `current_user.id` enforced | Yes |
| `PATCH` | `/api/v1/users/{user_id}/status` | `centre_administrator`, `system_administrator` | Admin role enforced | Yes |
| `GET` | `/api/v1/vault/documents` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `POST` | `/api/v1/vault/documents` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `DELETE` | `/api/v1/vault/documents/{doc_id}` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `GET` | `/api/v1/vault/documents/{doc_id}/download` | `citizen` | Owner `user_id` enforced (`403` for staff/admins/others) | Yes |
| `GET` | `/health` | Public | None (public endpoint) | Yes |
