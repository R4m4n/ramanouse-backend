# Ramanouse Labs Backend (`ramanouse-backend`)

Backend REST API (`/v1/*`), server-rendered Admin & Legal CMS (`/admin/*` with TOTP 2FA), and async email/retention worker for **Ramanouse Labs LLP (`ramanouse.com`)**.

## Prerequisites
- Python 3.12+
- MySQL 8+ (local or Docker) with database `ramanouse` (`utf8mb4_unicode_ci`)
- Optional Redis (for multi-worker Flask-Limiter storage; defaults to `memory://` in dev)

## Quick Local Setup
```bash
cd /Users/raman/Documents/Ramanouse/ramanouse/ramanouse-backend
cp .env.example .env

# Create virtual environment & install deps
python3.12 -m venv venv
./venv/bin/pip install -r requirements-dev.txt

# Apply migrations & seed initial database
./venv/bin/alembic -c migrations/alembic.ini upgrade head
./venv/bin/python -m seeder.seed_all

# Create initial admin account
./venv/bin/python scripts/create_admin.py

# Start API & background worker
./venv/bin/python run.py
# In a second terminal:
./venv/bin/python worker.py
```

Local admin console: `http://127.0.0.1:8000/admin/login` (enforces TOTP 2FA setup on first sign-in when `ADMIN_REQUIRE_2FA=1`).

## Testing & Code Quality
```bash
./venv/bin/ruff check .
./venv/bin/pytest -v
```
Tests use isolated SQLite temp files in `tests/conftest.py` and cover public API endpoints/ETags/CORS, legal placeholder/publish guards, contact & CV application validation/rate-limits/retention, and admin login/2FA/CRUD flows.

## Production Docker Deploy
See [docker-compose.yml](docker-compose.yml), [deploy/nginx.conf](deploy/nginx.conf), and [deploy/deploy.sh](deploy/deploy.sh).

- **MySQL + API + Worker (Backend only)**: `docker compose --env-file .env.prod up -d --build` (or `./deploy/deploy.sh`; `ramanouse-frontend` is deployed separately)
- **Database + Uploads Backup**: `./scripts/backup.sh`
- Refer to `/Users/raman/Documents/Ramanouse/ramanouse/RAMANOUSE_WEBSITE_ARCHITECTURE.md` for full endpoint, schema, and compliance documentation.
