# ramanouse-backend — AI Engineering Guide

Flask 3 + SQLAlchemy 2 + Alembic + MySQL 8 backend powering `api.ramanouse.com` (`/v1/*` JSON API + `/admin/*` Jinja2 CMS/inbox console + `worker.py` async mail/retention worker).

## Architecture Rules
Keep strict separation across layers:
- `controllers/`: HTTP route handlers, Marshmallow request parsing, auth/2FA guards, JSON response envelopes (`common/responses.py`). Never put SQLAlchemy queries directly in controllers; call `dao/` or `services/`.
- `services/`: Domain workflows (`upload_service.py`, `mail_service.py`, `retention_service.py`, `legal_service.py`, `public_service.py`).
- `dao/`: Database queries (`content_dao.py`, `legal_dao.py`, `inbox_dao.py`, `admin_dao.py`).
- `models/`: SQLAlchemy models exported cleanly from `models/__init__.py`.
- `schema/`: Marshmallow validation schemas (`validations.py`) and JSON serializers (`public.py`).
- `integrations/`: External clients (`mail.py`, `turnstile.py`, `revalidate.py`).
- `common/`: Cross-cutting helpers (`routes.py`, `responses.py`, `security.py`, `utils.py`).

## Key Mechanics
1. **Response Envelopes & Caching (`app.py`, `common/responses.py`)**:
   - All `/v1/*` error responses return `{"error": {"code": "...", "message": "...", "fields"?: {...}}}`.
   - GET `/v1/*` responses automatically receive `ETag` (MD5 of body) + `Cache-Control: public, max-age=60, s-maxage=3600` + `304 Not Modified` handling via `app.after_request`.
   - Admin mutations call `integrations/revalidate.py` (`POST REVALIDATE_URL` with `X-Revalidate-Secret`) to purge Next.js cache tags (`site`, `divisions`, `products`, `legal`, `blog`, `jobs`, `team`, `redirects`).
2. **Admin Security (`common/security.py`, `controllers/admin_auth.py`)**:
   - Argon2 password hashing (`argon2-cffi`).
   - Account lockout after `ADMIN_LOGIN_MAX_ATTEMPTS` for `ADMIN_LOCKOUT_MINUTES`.
   - Mandatory PyOTP TOTP 2FA (`/admin/2fa/setup`, `/admin/2fa`) unless `ADMIN_REQUIRE_2FA=0`.
   - Optional CIDR allowlist via `ADMIN_ALLOW_NETWORKS` (comma-separated).
   - Signed download tokens (`itsdangerous.URLSafeTimedSerializer`) for private CVs at `/admin/applications/cv/<token>` (`UPLOAD_PRIVATE_DIR` is never exposed statically).
3. **Uploads (`services/upload_service.py`)**:
   - Validates magic bytes (`common/security.detect_image_mime` / `detect_cv_mime`), strips EXIF metadata via Pillow, converts images to `.webp`, and generates `400w`, `800w`, `1200w` responsive variants in `UPLOAD_PUBLIC_DIR`.
4. **Legal Compiler & App Generator (`services/legal_service.py`)**:
   - `render_legal_markdown(content_md, site, doc, version)` expands `{{...}}` placeholders from `site_settings` and version metadata.
   - `publish_version()` scans for leftover `{{...}}` tokens and raises `UnresolvedPlaceholderError` if any remain unresolved.
   - `build_app_legal_markdown()` compiles product privacy/terms/data-deletion markdown directly from `Product`, `ProductDataInventory`, and `ProductSdk` rows.
5. **Email & Retention (`worker.py`, `services/mail_service.py`, `services/retention_service.py`)**:
   - Contact forms and job applications insert rows synchronously and enqueue `email_jobs` rows (`status='pending'`).
   - `worker.py` sends via Brevo REST API (`BREVO_API_KEY`) or SMTP (`SMTP_HOST`), with retries up to 5 attempts.
   - `run_retention_cleanup()` purges expired CV files/applications past `cv_retention_months` and anonymizes resolved contact PII past `contact_anonymize_months`.

## Key Commands
```bash
# Lint & test
./venv/bin/ruff check .
./venv/bin/pytest -v

# Database migrations
./venv/bin/alembic -c migrations/alembic.ini upgrade head

# Seed initial content & legal draft templates (idempotent)
./venv/bin/python -m seeder.seed_all

# Create or reset admin user
./venv/bin/python scripts/create_admin.py

# Run API server (local / prod) & background worker
./venv/bin/gunicorn --bind 0.0.0.0:8000 --workers 3 app:app
./venv/bin/python worker.py
```

See `/Users/raman/Documents/Ramanouse/ramanouse/RAMANOUSE_WEBSITE_ARCHITECTURE.md` for full route tables, schema columns, and integration contracts.
