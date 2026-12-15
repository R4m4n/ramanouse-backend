import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP_ROOT = tempfile.mkdtemp(prefix='ramanouse-test-')
os.environ['APP_ENV'] = 'testing'
os.environ['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
os.environ['RATELIMIT_STORAGE_URI'] = 'memory://'
os.environ['SECRET_KEY'] = 'test-secret-key-not-for-prod'
os.environ['ADMIN_SIGNING_KEY'] = 'test-signing-key-not-for-prod'
os.environ['UPLOAD_PUBLIC_DIR'] = os.path.join(_TMP_ROOT, 'public')
os.environ['UPLOAD_PRIVATE_DIR'] = os.path.join(_TMP_ROOT, 'private')
os.environ['TURNSTILE_BYPASS'] = '1'
os.environ['ADMIN_REQUIRE_2FA'] = '1'
os.environ['SESSION_COOKIE_SECURE'] = '0'

import pytest
from sqlalchemy import event

from app import app as flask_app, db, limiter
from common.security import generate_totp_secret, hash_password
from models.admin import AdminUser
from models.site_settings import SiteSetting
from seeder.seed_all import seed_blog, seed_divisions, seed_legal_docs, seed_products, seed_redirects, seed_settings

_FK_READY = False


def _enable_sqlite_fks():
    global _FK_READY
    if _FK_READY:
        return

    @event.listens_for(db.engine, 'connect')
    def _on_connect(dbapi_conn, _record):
        cursor = dbapi_conn.cursor()
        cursor.execute('PRAGMA foreign_keys=ON')
        cursor.close()

    _FK_READY = True
    db.engine.dispose()


@pytest.fixture
def app():
    flask_app.config['TESTING'] = True
    flask_app.config['WTF_CSRF_ENABLED'] = False
    limiter.reset()
    with flask_app.app_context():
        _enable_sqlite_fks()
        db.create_all()
        yield flask_app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seeded(app):
    seed_settings()
    divs = seed_divisions()
    products = seed_products(divs)
    seed_legal_docs(products)
    seed_blog(divs)
    seed_redirects(products)
    return {'divisions': divs, 'products': products}


@pytest.fixture
def complete_settings(seeded):
    s = db.session.get(SiteSetting, 1)
    s.legal_name = 'Ramanouse Labs LLP'
    s.brand_name = 'Ramanouse Labs'
    s.llpin = 'TEST-LLPIN-001'
    s.incorporation_date = '2025-01-15'
    s.registered_address = '100 Test Park, Bengaluru 560001, India'
    s.city_for_jurisdiction = 'Bengaluru'
    s.business_hours = 'Monday-Friday, 10:00-18:00 IST'
    s.grievance_officer_name = 'Grievance Test Officer'
    s.grievance_designation = 'Designated Officer'
    s.grievance_email = 'grievance@example.test'
    s.grievance_phone = '+91-0000000000'
    s.support_email = 'support@example.test'
    s.privacy_email = 'privacy@example.test'
    s.legal_email = 'legal@example.test'
    s.press_email = 'press@example.test'
    s.careers_email = 'careers@example.test'
    s.security_email = 'security@example.test'
    s.general_email = 'hello@example.test'
    db.session.commit()
    return s


@pytest.fixture
def admin_user(app):
    secret = generate_totp_secret()
    user = AdminUser(
        email='admin@example.test',
        full_name='Test Owner',
        password_hash=hash_password('SuperSecretPass123!'),
        totp_secret=secret,
        totp_enabled=True,
        role='owner',
        is_active=True,
    )
    db.session.add(user)
    db.session.commit()
    return user
