# Deploy to Render

**GitHub repo:** https://github.com/qasimexpo/clearpick

## Quick deploy (5 minutes)

### Step 1 — Connect Render to GitHub

1. Sign up / log in at [https://dashboard.render.com](https://dashboard.render.com)
2. Click **New +** → **Blueprint**
3. Connect GitHub and select **`qasimexpo/clearpick`**
4. Click **Deploy Blueprint**

### Step 2 — Set secret environment variables

Before or right after deploy, open the **clearpick** web service → **Environment** and add:

| Key | Value |
|-----|-------|
| `DATABASE_URL` | Copy from your local `.env` (Neon connection string) |
| `ADMIN_PASSWORD` | Your admin password |
| `ADMIN_EMAIL` | `qasimriaz.mdk@gmail.com` |
| `SECRET_KEY` | Copy from your local `.env` |

Render auto-sets `RENDER_EXTERNAL_HOSTNAME` — no action needed.

### Step 3 — Seed content (first time only)

After deploy succeeds, open **Shell** in the Render dashboard and run:

```bash
python manage.py create_admin
python manage.py fix_images
python manage.py seed_data
python manage.py seed_baby_kids
python manage.py seed_blogs
```

### Step 4 — Your live URL

```text
https://clearpick.onrender.com
```

(Exact URL shown on your Render service page.)

Use this URL for **Amazon Associates** website registration.

---

## Manual web service setup (alternative)

**New +** → **Web Service** → repo `qasimexpo/clearpick`:

- **Branch:** `master`
- **Build command:** `./build.sh`
- **Start command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- **Plan:** Free

Set the same environment variables as above.
