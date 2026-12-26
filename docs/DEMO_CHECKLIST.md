# SAHAYA Pre-Demo Checklist & Fallback Plan

## 1. Dummy Documents to Prepare (No Real Personal Data)
Prepare these synthetic placeholder files in a local `demo-docs/` folder before the demo:
- `sample-aadhaar.pdf` — Dummy PDF (`ID Proof / Aadhaar` type, under 2 MB)
- `sample-ration-card.pdf` — Dummy PDF (`Address Proof / Ration Card` type, under 2 MB)
- `sample-income-proof.png` — Dummy PNG image (`Income Proof` type, under 2 MB)
- `sample-certificate.pdf` — Dummy PDF used by Staff when completing a request and issuing a verifiable certificate

## 2. Pre-Demo Checklist (T-15 to T-0)
- [ ] **Start External Pinger:** Configure UptimeRobot / Cron-job.org to hit `https://sahaya2.netlify.app/api/health` every **5 to 10 minutes**.
  > **Note:** Supabase free-tier projects pause after **7 days of inactivity**, and Render free-tier services spin down after **15 minutes idle**. Because `/api/health` runs a trivial `SELECT 1` database query, the pinger keeps **both** Render warm and Supabase active!
- [ ] **Manual Warm-Up (T-10 min):** Open `https://sahaya2.netlify.app/api/health` in a browser 10 minutes before the demo and confirm `{"status":"ok"}` returns in `< 2s`.
- [ ] **Verify Demo Seed:** Confirm demo accounts (`citizen.anand@test.com`, `employee1.ernakulam@akshaya.test`, `admin.kaloor@akshaya.test`) log in cleanly.
- [ ] **Verify Razorpay Test Keys:** Confirm `RAZORPAY_KEY_ID` (`rzp_test_...`) and `RAZORPAY_KEY_SECRET` are set in Render so test-mode checkout opens.
- [ ] **Language & Font Check:** Click **മലയാളം** on the landing page and verify `Noto Sans Malayalam` renders cleanly and `html[lang="ml"]` is active.
- [ ] **Run Read-Only Smoke Test:**
  ```bash
  python scripts/smoke_test.py --base-url https://sahaya2.netlify.app
  ```

## 3. Fallback Plan (If Live Site / Render / Supabase Is Down)
1. **Local Live Run (Primary Fallback):**
   - Start PostgreSQL locally and run:
     - `cd backend && alembic upgrade head && uvicorn app.main:app --host 127.0.0.1 --port 8000`
     - `cd frontend && npm run dev`
   - Demo against `http://localhost:5173`.
2. **Pre-Recorded Walkthrough & Screenshots (Secondary Fallback):**
   - Keep a 3-minute screen recording and key screenshots of all 8 demo steps (Vault, Request, Slot Allotment, Payment, Public Track, QR Verify, Scorecard, Malayalam) ready in a local presentation folder.
