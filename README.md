# DO’VEE independent frontend and backend

This repository keeps the existing plain HTML/CSS/JavaScript frontend separate
from the Django backend:

```text
Do'Vee/
├── frontend/          # Netlify static site
│   ├── *.html         # Existing public pages
│   ├── assets/        # Existing CSS, JavaScript, images, and media
│   ├── netlify.toml   # Netlify build and API proxy configuration
│   └── README.md
└── backend/           # Railway Django project
    ├── manage.py
    ├── config/        # Django project settings and root URLs
    ├── veenails/      # Models, dashboard, templates, API, and tests
    ├── media/         # Uploaded backend media
    ├── requirements.txt          # Railway/PostgreSQL production
    ├── requirements-local.txt    # Local MySQL development
    ├── Procfile
    ├── railway.toml
    └── README.md
```

The frontend is not served by Django. It communicates with the backend through
the public DRF resources under `/api/`. The existing dashboard remains on
Railway and continues to use Django session authentication.

## Local development

Run the backend:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Run the frontend in another terminal:

```powershell
python -m http.server 8888 --directory frontend
```

Open `http://127.0.0.1:8888/`. The frontend's `assets/js/config.js` uses
`http://127.0.0.1:8000/api` on localhost.

## Deployment

- Netlify: set the base directory to `frontend`, publish directory to `.`,
  and replace `YOUR-RAILWAY-DOMAIN` in `frontend/netlify.toml`.
- Railway: set the root directory to `backend`, connect a PostgreSQL plugin,
  and configure the environment variables documented in `backend/README.md`.
