# SAHAYA Deployment Guide (Netlify + Render + Supabase)

This repository includes `netlify.toml` (frontend) and `render.yaml` (backend).

## 1. Supabase (PostgreSQL Database + Private Storage)
1. Create a new project in [Supabase](https://supabase.com).
2. Go to **Project Settings -> Database** and copy the **Connection string (URI)** (Session pooler or Direct connection). Replace `[YOUR-PASSWORD]` and use `postgresql+psycopg://...` as `DATABASE_URL`.
3. Go to **Storage -> Buckets**, create a **private** bucket named `sahaya-private-docs` (keep **Public bucket** unchecked).
4. Go to **Project Settings -> API** and copy:
   - **Project URL** -> `SUPABASE_URL`
   - **service_role secret** -> `SUPABASE_SERVICE_ROLE_KEY` (never expose in frontend!).

## 2. Render (FastAPI Backend)
1. Create a new **Blueprint** or **Web Service** in [Render](https://render.com) connected to this GitHub repo (`render.yaml` is pre-configured with `rootDir: backend`).
2. Set the secret environment variables in Render Dashboard:
   - `DATABASE_URL` = your Supabase Postgres URI (`postgresql+psycopg://...`)
   - `CORS_ORIGINS` = `https://<your-netlify-site>.netlify.app`
   - `SUPABASE_URL` = your Supabase Project URL
   - `SUPABASE_SERVICE_ROLE_KEY` = your Supabase `service_role` key
   - `SUPABASE_STORAGE_BUCKET` = `sahaya-private-docs`
3. Deploy. Render runs `pip install -r requirements.txt && alembic upgrade head` during the **build** phase (never on every boot) and starts Uvicorn with `--workers 1 --limit-concurrency 64` tuned for 512 MB RAM. If you ever need to run migrations manually, run `alembic upgrade head` from `backend/`.
4. Verify `https://<your-render-service>.onrender.com/health` returns `200 OK`.
5. **Daily Reminders Cron (Optional)**: Configure a Render Cron Job to call `POST https://<your-render-service>.onrender.com/api/v1/analytics/reminders/run` once daily with a System Administrator bearer token.

## 3. Netlify (React + Vite Frontend)
1. Create a new site in [Netlify](https://netlify.com) from this GitHub repo (`netlify.toml` is pre-configured with `base: frontend`, `publish: dist`, and SPA fallback).
2. In **Site configuration -> Environment variables**, add:
   - `VITE_API_URL` = `/api/v1` (or `https://<your-render-service>.onrender.com/api/v1` if bypassing Netlify's `/api/*` rewrite)
3. Trigger a deploy and verify the live URL loads and authenticates against Render.
