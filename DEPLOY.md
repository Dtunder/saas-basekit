# Deployment Guide

This guide provides step-by-step instructions to deploy your SaaS-BaseKit MVP. The architecture splits naturally into the Frontend (Streamlit) and Backend/API (FastAPI).

## Required Environment Variables
For any deployment environment, ensure the following environment variables are securely set:

| Variable | Description |
|---|---|
| `JWT_SECRET` | Secret key for signing JWTs. **MUST be at least 32 bytes long for HS256.** |
| `STRIPE_SECRET_KEY` | Your Stripe secret API key (starts with `sk_live_...` or `sk_test_...`). |
| `STRIPE_PRICE_ID` | The Stripe price ID for the subscription tier users will purchase. |
| `DATABASE_PATH` | Path to the SQLite database (e.g., `/data/saas_basekit.db` in a persistent volume). |
| `STRIPE_MOCK` | Set to `false` for production so actual Stripe network calls are made. |
| `STRIPE_WEBHOOK_SECRET` | Secret used to verify Stripe webhook signatures. |

---

## 1. Deploying the Backend (FastAPI) to Railway

Railway is an excellent platform for deploying the FastAPI backend and attaching a persistent volume for the SQLite database.

1. **Create an Account / Login** to [Railway.app](https://railway.app/).
2. **New Project:** Click "New Project" -> "Deploy from GitHub repo" and select your repository.
3. **Add a Volume (Crucial for SQLite):**
   - Go to your newly created service settings.
   - Navigate to the **Volumes** section and click "Add Volume".
   - Mount it to a path like `/data`.
4. **Set Environment Variables:**
   - Go to the **Variables** tab.
   - Add all the required variables listed above.
   - Specifically, set `DATABASE_PATH=/data/saas_basekit.db`.
5. **Configure the Start Command:**
   - Railway will detect the `requirements.txt`.
   - Go to **Settings** -> **Deploy** -> **Custom Start Command**.
   - Enter: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. **Generate a Domain:**
   - Go to **Settings** -> **Networking** -> "Generate Domain". This will be your webhook URL (e.g., `https://your-app.up.railway.app/webhook`).
   - Add this URL to your Stripe Dashboard webhook settings.

---

## 2. Deploying the Frontend (Streamlit) to Streamlit Community Cloud

Streamlit Community Cloud is the easiest way to host Streamlit apps for free directly from GitHub.

1. **Create an Account / Login** to [share.streamlit.io](https://share.streamlit.io/).
2. **New App:** Click "New app".
3. **Select Repository:** Choose your repository, branch, and set the "Main file path" to `app.py`.
4. **Set Environment Variables (Secrets):**
   - Before deploying (or by going to Settings -> Secrets after), you must configure your secrets.
   - Streamlit uses TOML format, but it parses `.env` style as well. Add your variables:
     ```toml
     JWT_SECRET = "your_secure_32_byte_secret_here"
     STRIPE_SECRET_KEY = "sk_live_..."
     STRIPE_PRICE_ID = "price_..."
     DATABASE_PATH = "saas_basekit.db"
     STRIPE_MOCK = "false"
     ```
     *(Note: If hosting the DB on Streamlit Cloud, remember that their storage is ephemeral. For production, you should connect Streamlit directly to the Railway API or host both on Railway using the provided `Dockerfile`)*.
5. **Deploy:** Click "Deploy!".

---

## Alternative: All-in-One Deployment (Docker)

If you prefer to host both services together on a VPS, Render, or Railway using Docker:

1. The provided `Dockerfile` will install requirements and start both Streamlit (port 8501) and FastAPI (port 8000) simultaneously.
2. Deploy the Docker container and map a persistent volume to the `/app` directory to persist `saas_basekit.db`.
