from functools import wraps

from flask import Blueprint, abort, redirect, request, session, url_for
from flask_login import current_user

from common.security import is_valid_admin_ip
from common.utils import client_ip
from dao.admin_dao import AdminDAO
from integrations.revalidate import RevalidateClient

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.before_request
def _enforce_admin_ip_allowlist():
    if not is_valid_admin_ip():
        abort(404)


@admin_bp.after_request
def _admin_security_headers(response):
    response.headers['Cache-Control'] = 'no-store'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['Referrer-Policy'] = 'same-origin'
    response.headers['X-Robots-Tag'] = 'noindex, nofollow'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: blob:; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    )
    return response


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_active:
            return redirect(url_for('admin.login', next=request.path))
        if current_user.totp_enabled and not session.get('admin_2fa_verified'):
            return redirect(url_for('admin.verify_2fa', next=request.path))
        return fn(*args, **kwargs)

    return wrapper


def audit_and_revalidate(
    action: str,
    entity: str,
    entity_id: str | int,
    diff: dict | None = None,
    tags: list[str] | None = None,
):
    AdminDAO.log_action(
        admin_user_id=current_user.id if current_user.is_authenticated else None,
        action=action,
        entity=entity,
        entity_id=entity_id,
        diff=diff or {},
        ip_address=client_ip(),
    )
    if tags:
        RevalidateClient.revalidate(tags)
