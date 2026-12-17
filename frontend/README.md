# DO’VEE static frontend

This folder is a plain HTML/CSS/JavaScript frontend for Netlify. It does not
use React or a JavaScript framework.

## Local preview

Start the Django backend:

```powershell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Serve this folder from another terminal:

```powershell
python -m http.server 8888 --directory frontend
```

Open `http://127.0.0.1:8888/`. `assets/js/config.js` automatically uses
`http://127.0.0.1:8000/api` on localhost.

## Netlify deployment

1. Create a Netlify site from this repository.
2. Set the Netlify base directory to `frontend` and the publish directory to `.`.
3. Replace `YOUR-RAILWAY-DOMAIN` in `netlify.toml` with the public Railway
   domain, for example `dovee-production.up.railway.app`.
4. In Railway, set `CORS_ALLOWED_ORIGINS` to the exact Netlify URL.
5. Deploy the frontend. `/api/*` requests are proxied to Railway, so the
   browser does not need a separate CORS origin for normal frontend use.

The Django dashboard, database, and staff authentication remain in
`backend/` on Railway. The static frontend only reads public API resources
and uses the existing WhatsApp flow for appointment and contact requests.
