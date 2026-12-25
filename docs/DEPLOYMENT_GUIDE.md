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
   - `ALLOWED_ORIGINS` = `https://<your-netlify-site>.netlify.app`
   - `SUPABASE_URL` = your Supabase Project URL
   - `SUPABASE_SERVICE_ROLE_KEY` = your Supabase `service_role` key
   - `SUPABASE_STORAGE_BUCKET` = `sahaya-private-docs`
3. Deploy. Render will run `pip install -r requirements.txt && alembic upgrade head` and start Uvicorn.
4. Verify `https://<your-render-service>.onrender.com/health` returns `200 OK`.
5. **Daily Reminders Cron (Optional)**: Configure a Render Cron Job to call `POST https://<your-render-service>.onrender.com/api/v1/analytics/reminders/run` once daily with a System Administrator bearer token.

## 3. Netlify (React + Vite Frontend)
1. Create a new site in [Netlify](https://netlify.com) from this GitHub repo (`netlify.toml` is pre-configured with `base: frontend`, `publish: dist`, and SPA fallback).
2. In **Site configuration -> Environment variables**, add:
   - `VITE_API_BASE_URL` = `https://<your-render-service>.onrender.com/api/v1`
3. Trigger a deploy and verify the live URL loads and authenticates against Render.
