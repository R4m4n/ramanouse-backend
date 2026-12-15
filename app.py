import hashlib
import os

from flask import Flask, request
from flask_cors import CORS
from flask_limiter import Limiter
from flask_login import LoginManager
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

from common.responses import api_error
from common.security import rate_limit_key
from config.config import Config

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config.from_object(Config)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1)

os.makedirs(app.config['UPLOAD_PUBLIC_DIR'], exist_ok=True)
os.makedirs(app.config['UPLOAD_PRIVATE_DIR'], exist_ok=True)

db = SQLAlchemy(app)
migrate = Migrate(app, db, compare_type=True)
ma = Marshmallow(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = 'admin.login'
login_manager.session_protection = 'strong'

limiter = Limiter(
    key_func=rate_limit_key,
    app=app,
    storage_uri=app.config['RATELIMIT_STORAGE_URI'],
    default_limits=[],
)

CORS(
    app,
    resources={
        r'/v1/*': {
            'origins': app.config['CORS_ORIGINS'],
            'methods': ['GET', 'POST', 'OPTIONS'],
            'allow_headers': ['Content-Type', 'Accept', 'If-None-Match'],
        }
    },
)


@app.after_request
def _cache_and_etag_headers(response):
    if request.path.startswith('/v1/') and request.method == 'GET' and response.status_code == 200:
        if 'Cache-Control' not in response.headers:
            response.headers['Cache-Control'] = 'public, max-age=60, stale-while-revalidate=300'
        if not response.direct_passthrough:
            data = response.get_data()
            etag = '"' + hashlib.sha256(data).hexdigest()[:24] + '"'
            response.headers['ETag'] = etag
            if_none_match = request.headers.get('If-None-Match')
            if if_none_match and etag in {tag.strip() for tag in if_none_match.split(',')}:
                response.status_code = 304
                response.set_data(b'')
    return response


def _register_error_handlers():
    @app.errorhandler(400)
    def handle_400(err):
        if request.path.startswith('/v1/'):
            return api_error('bad_request', getattr(err, 'description', 'Bad request.'), 400)
        return err

    @app.errorhandler(404)
    def handle_404(err):
        if request.path.startswith('/v1/'):
            return api_error('not_found', 'Resource not found.', 404)
        return err

    @app.errorhandler(410)
    def handle_410(err):
        if request.path.startswith('/v1/'):
            return api_error('gone', getattr(err, 'description', 'Resource is no longer available.'), 410)
        return err

    @app.errorhandler(413)
    def handle_413(_err):
        if request.path.startswith('/v1/'):
            return api_error('payload_too_large', 'Uploaded file exceeds maximum allowed size.', 413)
        return 'Payload too large', 413

    @app.errorhandler(429)
    def handle_429(_err):
        if request.path.startswith('/v1/'):
            return api_error('rate_limited', 'Too many requests. Please try again later.', 429)
        return 'Too many requests', 429

    @app.errorhandler(500)
    def handle_500(_err):
        if request.path.startswith('/v1/'):
            return api_error('internal_error', 'An internal server error occurred.', 500)
        return 'Internal server error', 500


_register_error_handlers()

import models  # noqa: E402,F401


@login_manager.user_loader
def _load_admin_user(user_id: str):
    from models.admin import AdminUser

    try:
        return db.session.get(AdminUser, int(user_id))
    except (TypeError, ValueError):
        return None


import controllers  # noqa: E402,F401
