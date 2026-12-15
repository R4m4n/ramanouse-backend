import os

from flask import Blueprint, current_app, jsonify, make_response, send_from_directory
from sqlalchemy import text

from app import db
from common.routes import Routes

health_bp = Blueprint('health', __name__)


@health_bp.route(Routes.HEALTH, methods=['GET'])
def healthz():
    db_ok = True
    try:
        db.session.execute(text('SELECT 1'))
    except Exception:
        db_ok = False

    status_code = 200 if db_ok else 503
    return make_response(
        jsonify({
            'status': 'ok' if db_ok else 'degraded',
            'db': 'ok' if db_ok else 'down',
            'version': current_app.config.get('APP_VERSION', '0.1.0'),
        }),
        status_code,
    )


@health_bp.route(Routes.UPLOADS_PUBLIC, methods=['GET'])
def serve_public_upload(filename: str):
    public_dir = os.path.abspath(current_app.config['UPLOAD_PUBLIC_DIR'])
    resp = send_from_directory(public_dir, filename)
    resp.headers['Cache-Control'] = 'public, max-age=31536000, immutable'
    return resp
