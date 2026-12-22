# DO’VEE Django backend

This directory contains the Django project, models, staff dashboard,
authentication, REST API, serializers, and database logic.

## Local run

Install local dependencies, including MySQL support:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-local.txt
```

From the repository root:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Copy `.env.example` to `.env`, then add your local MySQL password and a
development secret key:

```powershell
Copy-Item backend\.env.example backend\.env
```

Then edit `backend/.env` and set `MYSQL_PASSWORD` and `SECRET_KEY`.
Generate a local secret key with:

```powershell
.\.venv\Scripts\python.exe -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

The `.env` file is ignored by Git and must never be committed.

The API is available at `http://127.0.0.1:8000/api/` and the dashboard at
`http://127.0.0.1:8000/dashboard/`.

## Railway deployment

In Railway, set the repository root directory to `backend`.
Railway installs `backend/requirements.txt`, which contains PostgreSQL
support through `psycopg[binary]` and does not install `mysqlclient`.

Required environment variables:

```text
SECRET_KEY=<long-random-secret>
DEBUG=false
ALLOWED_HOSTS=<railway-domain>
DATABASE_URL=<railway-postgresql-url>
CORS_ALLOWED_ORIGINS=<exact-netlify-url>
CSRF_TRUSTED_ORIGINS=<exact-netlify-url>
```

For the current Netlify frontend, use:

```text
CORS_ALLOWED_ORIGINS=https://do-vee.netlify.app
CSRF_TRUSTED_ORIGINS=https://do-vee.netlify.app
```

The `DATABASE_URL` variable is supplied by the Railway PostgreSQL plugin.
Railway runs `gunicorn config.wsgi:application` from `Procfile` or
`railway.toml`.

For uploaded images, attach a Railway volume and mount it to the backend
`media/` directory. The database stores image paths, while the volume stores
the uploaded files.
