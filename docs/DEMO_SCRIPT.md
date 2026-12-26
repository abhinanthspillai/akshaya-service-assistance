# SAHAYA One-Page Live Demo Script

**Live URL:** `https://sahaya2.netlify.app`

---

## Step 1 — Landing, Schemes & Malayalam Toggle (Unauthenticated)
- **Click:** Open `https://sahaya2.netlify.app` -> click **മലയാളം** in the top bar -> click **Schemes / പദ്ധതികൾ** -> click **English** back.
- **Say:** "SAHAYA is a bilingual citizen service companion for Kerala's Akshaya Centres. Citizens can browse verified schemes and toggle between English and Malayalam across every screen."

## Step 2 — Family Profile & Private Document Vault (Citizen)
- **Account:** Citizen (`citizen.anand@test.com`)
- **Click:** Sign in -> **Family & Vault** (`/vault`) -> add a family member (e.g., *Meera Nair*, Spouse) -> upload dummy `sample-aadhaar.pdf` with an expiry date.
- **Say:** "Citizens store family profiles and documents in a private vault with a 50 MB quota. Staff can never see the vault—only documents explicitly attached to a request."

## Step 3 — New Request with Vault Reuse & Submission (Citizen)
- **Account:** Citizen (`citizen.anand@test.com`)
- **Click:** **Services** (`/services`) -> choose a paid service -> **Apply** -> select family member as applicant -> choose Akshaya Centre -> **Choose from Private Vault** (`sample-aadhaar.pdf`) -> **Submit Request**. Note the `SHY-...` tracking code.
- **Say:** "Attaching from the vault copies the file into the request so deleting it later from the vault never affects submitted applications."

## Step 4 — Staff Review & Visit Slot Allotment (Staff)
- **Account:** Staff (`employee1.ernakulam@akshaya.test`)
- **Click:** Sign in -> **Work Queue** (`/queue`) -> open the request -> **Accept & Start Review** -> approve documents -> **Require Citizen Centre Visit** -> **Allot Slot** (next working day, time, attending staff).
- **Say:** "Per Akshaya workflow, staff allot the 1-to-1 visit slot within the Manager's configured working calendar and double-booking is prevented at the database level."

## Step 5 — Visit Postponement & Re-Allotment (Citizen -> Staff)
- **Account:** Citizen (`citizen.anand@test.com`) -> then Staff (`employee1.ernakulam@akshaya.test`)
- **Click (Citizen):** Open request -> click **Postpone** (shows `1/3 postponements used`).
- **Click (Staff):** Re-allot a new slot -> mark **Visited / Attended**.
- **Say:** "Citizens can postpone up to 3 times; each postponement returns the request to staff to allot a new slot."

## Step 6 — Payment & Certificate Issuance (Staff -> Citizen -> Staff)
- **Account:** Staff -> Citizen -> Staff
- **Click (Staff):** **Request Payment** -> **(Citizen)** **Pay Now** (Razorpay test mode) -> **(Staff)** upload dummy `sample-certificate.pdf` -> **Complete Request**.
- **Say:** "Once completed, SAHAYA generates a SHA-256 verification record and QR code for the issued certificate."

## Step 7 — Public Tracking & QR Verification (Unauthenticated)
- **Click:** Log out -> open `/track` -> enter `SHY-...` tracking code -> open `/verify` -> enter `VRF-...` verification code.
- **Say:** "Public tracking shows only service, status, and dates—no personal data. Certificate verification confirms the file hash was issued through SAHAYA (and states it does not replace official government verification)."

## Step 8 — Citizen Rating & Manager Scorecard (Citizen -> Manager -> Admin)
- **Account:** Citizen -> Manager (`admin.kaloor@akshaya.test`) -> System Administrator
- **Click (Citizen):** Open completed request -> submit 5-star rating & comment.
- **Click (Manager):** **Dashboard** (`/admin/dashboard`) -> show **Centre Analytics**, **Slot Settings**, and **Centre Scorecard** (staff metrics visible only to Manager & Admin).
- **Click (Admin):** **SysAdmin Dashboard** (`/sysadmin/dashboard`) -> show **Platform Analytics**, **Audit Logs**, and **Schemes & Eligibility Rules**.
- **Say:** "Scorecards aggregate real ratings, completion times, and on-time rates, while platform analytics and audit logs give administrators full oversight."
