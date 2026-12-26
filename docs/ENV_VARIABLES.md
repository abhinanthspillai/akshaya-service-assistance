# SAHAYA Environment Variables

No real values or secrets are stored here. Copy placeholders from `.env.example` and set real secrets only in Render / Netlify / local `.env`.

| Name | Service | Purpose | Placeholder | Secret? |
| --- | --- | --- | --- | --- |
| `APP_ENV` | Backend (Render) | Runtime environment (`development` / `production`) | `production` | No |
| `LOG_LEVEL` | Backend (Render) | Structured logging level | `INFO` | No |
| `DATABASE_URL` | Backend (Render) | Supabase PostgreSQL connection string (`postgresql+psycopg://...`) | `postgresql+psycopg://user:password@host:5432/postgres` | **Yes** |
| `JWT_SECRET_KEY` | Backend (Render) | HMAC signing key for JWT access tokens (min 32 chars) | `replace_with_secure_secret_at_least_32_chars_long` | **Yes** |
| `JWT_ALGORITHM` | Backend (Render) | JWT signing algorithm | `HS256` | No |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Backend (Render) | Access token lifetime in minutes | `60` | No |
| `CORS_ORIGINS` | Backend (Render) | Comma-separated allowed browser origins | `https://sahaya2.netlify.app` | No |
| `FILE_STORAGE_PATH` | Backend (Render) | Local fallback storage root directory | `./storage` | No |
| `MAX_UPLOAD_SIZE_BYTES` | Backend (Render) | Maximum per-file upload size in bytes (10 MB) | `10485760` | No |
| `VAULT_QUOTA_BYTES` | Backend (Render) | Per-user private vault storage limit in bytes (50 MB) | `52428800` | No |
| `STORAGE_BACKEND` | Backend (Render) | Storage driver (`local` or `supabase`) | `supabase` | No |
| `SUPABASE_URL` | Backend (Render) | Supabase Project URL for private Storage | `https://your-project.supabase.co` | No |
| `SUPABASE_SERVICE_ROLE_KEY` | Backend (Render) | Supabase `service_role` key for private bucket access | `replace_with_supabase_service_role_key` | **Yes** |
| `SUPABASE_STORAGE_BUCKET` | Backend (Render) | Private Supabase Storage bucket name | `sahaya-private-docs` | No |
| `RAZORPAY_KEY_ID` | Backend (Render) | Razorpay test/live API key ID | `rzp_test_placeholder` | **Yes** |
| `RAZORPAY_KEY_SECRET` | Backend (Render) | Razorpay test/live API secret | `placeholder_secret` | **Yes** |
| `VITE_API_URL` | Frontend (Netlify) | API base URL (`/api/v1` via Netlify rewrite or full Render `/api/v1` URL) | `/api/v1` | No |
