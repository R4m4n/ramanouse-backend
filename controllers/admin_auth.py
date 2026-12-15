from datetime import timedelta

from flask import flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user

from app import db
from common.security import (
    generate_totp_secret,
    totp_provisioning_uri,
    totp_qr_svg_data_uri,
    verify_password,
    verify_totp,
)
from common.utils import client_ip, utcnow
from config.config import Config
from controllers.admin_helpers import admin_bp, admin_required, audit_and_revalidate
from dao.admin_dao import AdminDAO
from dao.content_dao import BlogDAO, JobDAO
from dao.inbox_dao import InboxDAO
from dao.legal_dao import LegalDAO
from models.careers import JobApplication
from models.contact import ContactMessage
from services.legal_service import LegalService


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated and (not current_user.totp_enabled or session.get('admin_2fa_verified')):
        return redirect(url_for('admin.dashboard'))

    if request.method == 'GET':
        return render_template('admin/login.html')

    email = (request.form.get('email') or '').strip().lower()
    password = request.form.get('password') or ''
    user = AdminDAO.get_by_email(email)

    now = utcnow()
    if user and user.locked_until and user.locked_until > now:
        flash('Account temporarily locked after failed login attempts. Try again later.', 'error')
        return render_template('admin/login.html', email=email), 429

    if not user or not user.is_active or not verify_password(user.password_hash, password):
        if user:
            user.failed_login_count += 1
            if user.failed_login_count >= Config.ADMIN_LOGIN_MAX_ATTEMPTS:
                user.locked_until = now + timedelta(minutes=Config.ADMIN_LOCKOUT_MINUTES)
            db.session.commit()
            AdminDAO.log_action(user.id, 'login_failed', 'admin_user', user.id, ip_address=client_ip())
        flash('Invalid email or password.', 'error')
        return render_template('admin/login.html', email=email), 401

    user.failed_login_count = 0
    user.locked_until = None
    db.session.commit()

    session.clear()
    session.permanent = True
    login_user(user, remember=False)

    if not user.totp_enabled:
        if Config.ADMIN_REQUIRE_2FA:
            session['admin_2fa_verified'] = False
            return redirect(url_for('admin.setup_2fa'))
        session['admin_2fa_verified'] = True
        user.last_login_at = utcnow()
        db.session.commit()
        return redirect(url_for('admin.dashboard'))

    session['admin_2fa_verified'] = False
    return redirect(url_for('admin.verify_2fa', next=request.args.get('next') or ''))


@admin_bp.route('/2fa/setup', methods=['GET', 'POST'])
def setup_2fa():
    if not current_user.is_authenticated or not current_user.is_active:
        return redirect(url_for('admin.login'))

    if not current_user.totp_secret:
        current_user.totp_secret = generate_totp_secret()
        db.session.commit()

    uri = totp_provisioning_uri(current_user.totp_secret, current_user.email)
    qr_uri = totp_qr_svg_data_uri(uri)

    if request.method == 'GET':
        return render_template('admin/2fa_setup.html', qr_uri=qr_uri, secret=current_user.totp_secret)

    code = (request.form.get('code') or '').strip()
    if not verify_totp(current_user.totp_secret, code):
        flash('Invalid 6-digit authenticator code. Please check device clock and try again.', 'error')
        return render_template('admin/2fa_setup.html', qr_uri=qr_uri, secret=current_user.totp_secret), 400

    current_user.totp_enabled = True
    current_user.last_login_at = utcnow()
    db.session.commit()
    session['admin_2fa_verified'] = True
    audit_and_revalidate('enable_2fa', 'admin_user', current_user.id)
    flash('Two-factor authentication enabled.', 'ok')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/2fa', methods=['GET', 'POST'])
def verify_2fa():
    if not current_user.is_authenticated or not current_user.is_active:
        return redirect(url_for('admin.login'))
    if not current_user.totp_enabled:
        return redirect(url_for('admin.setup_2fa'))
    if session.get('admin_2fa_verified'):
        return redirect(url_for('admin.dashboard'))

    if request.method == 'GET':
        return render_template('admin/2fa_verify.html')

    code = (request.form.get('code') or '').strip()
    if not verify_totp(current_user.totp_secret, code):
        AdminDAO.log_action(current_user.id, '2fa_failed', 'admin_user', current_user.id, ip_address=client_ip())
        flash('Invalid authenticator code.', 'error')
        return render_template('admin/2fa_verify.html'), 401

    session['admin_2fa_verified'] = True
    current_user.last_login_at = utcnow()
    db.session.commit()
    audit_and_revalidate('login', 'admin_user', current_user.id)
    nxt = request.args.get('next') or ''
    return redirect(nxt if nxt.startswith('/admin') else url_for('admin.dashboard'))


@admin_bp.route('/logout', methods=['POST'])
@admin_required
def logout():
    audit_and_revalidate('logout', 'admin_user', current_user.id)
    logout_user()
    session.clear()
    return redirect(url_for('admin.login'))


@admin_bp.route('', methods=['GET'])
@admin_bp.route('/', methods=['GET'])
@admin_required
def dashboard():
    new_messages = ContactMessage.query.filter_by(status='new').count()
    new_applications = JobApplication.query.filter_by(status='new').count()
    draft_posts = [p for p in BlogDAO.list_all_admin() if p.status != 'published']
    open_jobs = len(JobDAO.list_open())
    unresolved_legal = LegalService.list_unresolved_documents()
    draft_legal_count = sum(
        1 for doc in LegalDAO.list_all_documents() if LegalDAO.current_published_version(doc) is None
    )
    recent_msgs = InboxDAO.list_contact_messages()[:5]
    recent_apps = InboxDAO.list_applications()[:5]
    return render_template(
        'admin/dashboard.html',
        page='dashboard',
        new_messages=new_messages,
        new_applications=new_applications,
        draft_posts_count=len(draft_posts),
        open_jobs=open_jobs,
        unresolved_legal=unresolved_legal,
        draft_legal_count=draft_legal_count,
        recent_msgs=recent_msgs,
        recent_apps=recent_apps,
    )


@admin_bp.route('/revalidate', methods=['POST'])
@admin_required
def revalidate_all():
    tags = ['site', 'divisions', 'products', 'legal', 'blog', 'team', 'jobs', 'redirects']
    audit_and_revalidate('revalidate_all', 'site', 1, tags=tags)
    flash('Triggered Next.js on-demand revalidation for all content tags.', 'ok')
    return redirect(url_for('admin.dashboard'))
