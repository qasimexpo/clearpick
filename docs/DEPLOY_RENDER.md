# Deploy to Render

## 1. Push to GitHub (already done if you used the setup script)

## 2. Create Render service

1. Go to [https://dashboard.render.com](https://dashboard.render.com)
2. **New +** → **Blueprint** → connect your GitHub repo
3. Render reads `render.yaml` and creates the web service

Or manually: **New +** → **Web Service** → connect repo:
- **Build command:** `./build.sh`
- **Start command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`

## 3. Required environment variables (Render dashboard → Environment)

| Variable | Value |
|----------|-------|
| `DATABASE_URL` | Your Neon PostgreSQL connection string |
| `SECRET_KEY` | Django secret (or use auto-generated) |
| `DEBUG` | `False` |
| `SITE_NAME` | `ClearPick` |
| `ADMIN_PASSWORD` | Your admin password |
| `ADMIN_EMAIL` | Your email |

`RENDER_EXTERNAL_HOSTNAME` is set automatically by Render.

## 4. After first deploy

Open the Render **Shell** for your service and run:

```bash
python manage.py create_admin
python manage.py fix_images
python manage.py seed_baby_kids
python manage.py seed_blogs
```

## 5. Your live URL

`https://clearpick.onrender.com` (or the name Render assigns)

Use this URL for **Amazon Associates** signup.
