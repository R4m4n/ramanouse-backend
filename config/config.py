import os
from datetime import timedelta

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _env_bool(name: str, default: str = '0') -> bool:
    return os.getenv(name, default).strip().lower() in ('1', 'true', 'yes', 'on')


def _env_list(name: str, default: str = '') -> list[str]:
    raw = os.getenv(name, default)
    return [item.strip() for item in raw.split(',') if item.strip()]


class Config:
    APP_NAME = 'RamanouseLabsAPI'
    APP_VERSION = os.getenv('APP_VERSION', '0.1.0')
    APP_ENV = os.getenv('APP_ENV', 'development').strip().lower()
    PORT = int(os.getenv('PORT', 8000))

    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-secret-key-change-me')
    ADMIN_SIGNING_KEY = os.getenv('ADMIN_SIGNING_KEY', SECRET_KEY)

    SQLALCHEMY_DATABASE_URI = os.getenv(
        'SQLALCHEMY_DATABASE_URI',
        'mysql+pymysql://ramanouse:ramanouse@127.0.0.1:3306/ramanouse?charset=utf8mb4',
    )
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True, 'pool_recycle': 280}
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    RATELIMIT_STORAGE_URI = os.getenv('RATELIMIT_STORAGE_URI', 'memory://')
    RATELIMIT_HEADERS_ENABLED = True

    SITE_URL = os.getenv('SITE_URL', 'https://ramanouse.com').rstrip('/')
    API_URL = os.getenv('API_URL', 'https://api.ramanouse.com').rstrip('/')
    CORS_ORIGINS = _env_list('CORS_ORIGINS', 'https://ramanouse.com')
    FRONTEND_URL = os.getenv('FRONTEND_URL', 'http://127.0.0.1:3002').rstrip('/')
    REVALIDATE_SECRET = os.getenv('REVALIDATE_SECRET', '')
    REVALIDATE_TIMEOUT = float(os.getenv('REVALIDATE_TIMEOUT', 5))

    UPLOAD_PUBLIC_DIR = os.path.abspath(
        os.getenv('UPLOAD_PUBLIC_DIR', os.path.join(BASE_DIR, 'data', 'uploads', 'public'))
    )
    UPLOAD_PRIVATE_DIR = os.path.abspath(
        os.getenv('UPLOAD_PRIVATE_DIR', os.path.join(BASE_DIR, 'data', 'uploads', 'private'))
    )
    UPLOAD_PUBLIC_URL_PREFIX = os.getenv('UPLOAD_PUBLIC_URL_PREFIX', '/uploads/public').rstrip('/')
    MAX_UPLOAD_IMAGE_MB = int(os.getenv('MAX_UPLOAD_IMAGE_MB', 10))
    MAX_CV_MB = int(os.getenv('MAX_CV_MB', 5))
    MAX_CONTENT_LENGTH = max(MAX_UPLOAD_IMAGE_MB, MAX_CV_MB, 10) * 1024 * 1024

    ADMIN_ALLOW_NETWORKS = _env_list('ADMIN_ALLOW_NETWORKS', '')
    ADMIN_SESSION_HOURS = int(os.getenv('ADMIN_SESSION_HOURS', 12))
    ADMIN_REQUIRE_2FA = _env_bool('ADMIN_REQUIRE_2FA', '1')
    ADMIN_LOGIN_MAX_ATTEMPTS = int(os.getenv('ADMIN_LOGIN_MAX_ATTEMPTS', 5))
    ADMIN_LOCKOUT_MINUTES = int(os.getenv('ADMIN_LOCKOUT_MINUTES', 15))
    PERMANENT_SESSION_LIFETIME = timedelta(hours=ADMIN_SESSION_HOURS)

    SESSION_COOKIE_NAME = 'ramanouse_admin'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'
    SESSION_COOKIE_SECURE = _env_bool('SESSION_COOKIE_SECURE', '0' if APP_ENV == 'development' else '1')
    WTF_CSRF_TIME_LIMIT = 3600 * 4

    INITIAL_ADMIN_EMAIL = os.getenv('INITIAL_ADMIN_EMAIL', 'owner@ramanouse.com')
    INITIAL_ADMIN_PASSWORD = os.getenv('INITIAL_ADMIN_PASSWORD', '')

    TURNSTILE_SITE_KEY = os.getenv('TURNSTILE_SITE_KEY', '')
    TURNSTILE_SECRET_KEY = os.getenv('TURNSTILE_SECRET_KEY', '')
    TURNSTILE_BYPASS = _env_bool('TURNSTILE_BYPASS', '1' if APP_ENV == 'development' else '0')
    TURNSTILE_TIMEOUT = float(os.getenv('TURNSTILE_TIMEOUT', 5))

    BREVO_API_KEY = os.getenv('BREVO_API_KEY', '')
    BREVO_SENDER_EMAIL = os.getenv('BREVO_SENDER_EMAIL', 'noreply@ramanouse.com')
    BREVO_SENDER_NAME = os.getenv('BREVO_SENDER_NAME', 'Ramanouse Labs')
    BREVO_TIMEOUT = float(os.getenv('BREVO_TIMEOUT', 10))

    SMTP_HOST = os.getenv('SMTP_HOST', '')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USER = os.getenv('SMTP_USER', '')
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
    SMTP_USE_TLS = _env_bool('SMTP_USE_TLS', '1')
    SMTP_FROM = os.getenv('SMTP_FROM', BREVO_SENDER_EMAIL)

    WORKER_POLL_SECONDS = int(os.getenv('WORKER_POLL_SECONDS', 5))
    RETENTION_INTERVAL_HOURS = int(os.getenv('RETENTION_INTERVAL_HOURS', 24))
