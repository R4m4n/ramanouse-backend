from io import BytesIO
from unittest.mock import patch

import pyotp
from PIL import Image

from app import db
from dao.legal_dao import LegalDAO
from models.admin import AuditLog
from models.careers import Job
from models.media import MediaAsset
from common.utils import utcnow


def _login_admin(client, admin_user):
    resp = client.post(
        '/admin/login',
        data={'email': admin_user.email, 'password': 'SuperSecretPass123!'},
        follow_redirects=False,
    )
    assert resp.status_code == 302
    assert '/admin/2fa' in resp.headers['Location']

    code = pyotp.TOTP(admin_user.totp_secret).now()
    twofa = client.post('/admin/2fa', data={'code': code}, follow_redirects=False)
    assert twofa.status_code == 302
    assert twofa.headers['Location'].endswith('/admin') or twofa.headers['Location'].endswith('/admin/')


def test_admin_login_2fa_and_lockout(client, admin_user):
    # Requires auth
    unauth = client.get('/admin/', follow_redirects=False)
    assert unauth.status_code == 302
    assert '/admin/login' in unauth.headers['Location']

    # Wrong passwords lock out after 5 attempts
    for _ in range(5):
        bad = client.post('/admin/login', data={'email': admin_user.email, 'password': 'wrong'})
        assert bad.status_code == 401
    locked = client.post('/admin/login', data={'email': admin_user.email, 'password': 'SuperSecretPass123!'})
    assert locked.status_code == 429

    # Reset lock and test valid 2FA flow
    admin_user.failed_login_count = 0
    admin_user.locked_until = None
    db.session.commit()
    _login_admin(client, admin_user)

    dash = client.get('/admin/')
    assert dash.status_code == 200
    assert dash.headers.get('X-Frame-Options') == 'DENY'
    assert 'noindex' in dash.headers.get('X-Robots-Tag', '')


def test_admin_settings_revalidate_legal_publish_and_audit(client, seeded, admin_user):
    _login_admin(client, admin_user)

    # Attempting to publish privacy before filling settings fails with error flash
    doc = LegalDAO.get_company_by_slug('privacy')
    ver = LegalDAO.latest_version(doc)
    fail_pub = client.post(
        f'/admin/legal/{doc.id}/publish/{ver.id}',
        data={'effective_date': '2026-12-15'},
        follow_redirects=True,
    )
    assert fail_pub.status_code == 200
    assert b'Cannot publish' in fail_pub.data

    # Fill site settings via admin form (mocks Next.js revalidate call)
    with patch('controllers.admin_helpers.RevalidateClient.revalidate') as mock_reval:
        save_resp = client.post(
            '/admin/settings',
            data={
                'legal_name': 'Ramanouse Labs LLP',
                'brand_name': 'Ramanouse Labs',
                'llpin': 'AAA-1234',
                'incorporation_date': '2025-01-15',
                'registered_address': 'Bengaluru, Karnataka, India',
                'city_for_jurisdiction': 'Bengaluru',
                'gstin': '',
                'designated_partners': '[]',
                'general_email': 'hello@example.test',
                'support_email': 'support@example.test',
                'privacy_email': 'privacy@example.test',
                'legal_email': 'legal@example.test',
                'press_email': 'press@example.test',
                'careers_email': 'careers@example.test',
                'security_email': 'security@example.test',
                'business_hours': 'Mon-Fri 10:00-18:00 IST',
                'grievance_officer_name': 'Officer Name',
                'grievance_designation': 'Grievance Officer',
                'grievance_email': 'grievance@example.test',
                'grievance_phone': '+91-1234567890',
                'grievance_address': '',
                'socials': '{}',
                'home_stats': '[]',
                'announcement_banner': '{}',
                'app_ads_txt': '# test\n',
                'cv_retention_months': '12',
                'contact_anonymize_months': '24',
            },
            follow_redirects=True,
        )
        assert save_resp.status_code == 200
        mock_reval.assert_called()

        # Publish privacy doc now -> succeeds & triggers revalidation
        ok_pub = client.post(
            f'/admin/legal/{doc.id}/publish/{ver.id}',
            data={'effective_date': '2026-12-15'},
            follow_redirects=True,
        )
        assert ok_pub.status_code == 200
        assert b'Published' in ok_pub.data

    assert AuditLog.query.filter_by(action='publish', entity='legal_version').count() == 1


def test_admin_media_webp_upload_and_signed_cv_download(client, complete_settings, admin_user):
    _login_admin(client, admin_user)

    # Upload PNG image -> converted to WebP + responsive variants
    img_buf = BytesIO()
    Image.new('RGB', (1400, 900), color=(0, 217, 139)).save(img_buf, format='PNG')
    img_buf.seek(0)
    up = client.post(
        '/admin/media',
        data={'alt': 'Aurora hero preview', 'image_file': (img_buf, 'hero.png')},
        content_type='multipart/form-data',
        follow_redirects=True,
    )
    assert up.status_code == 200
    asset = MediaAsset.query.first()
    assert asset is not None
    assert asset.mime == 'image/webp'
    assert asset.path.endswith('.webp')
    assert 'w400' in asset.variants and 'w800' in asset.variants and 'w1200' in asset.variants

    # Submit job application and verify admin signed CV download
    job = Job(slug='qa-lead', title='QA Lead', status='open', posted_at=utcnow())
    db.session.add(job)
    db.session.commit()

    apply_resp = client.post(
        '/v1/jobs/qa-lead/apply',
        data={
            'name': 'Sam Tester',
            'email': 'sam@example.com',
            'consent': 'true',
            'cv': (BytesIO(b'%PDF-1.7\n%test\n'), 'sam-cv.pdf'),
        },
        content_type='multipart/form-data',
    )
    assert apply_resp.status_code == 201
    app_id = apply_resp.get_json()['id']

    detail = client.get(f'/admin/applications/{app_id}')
    assert detail.status_code == 200
    html = detail.get_data(as_text=True)
    import re

    m = re.search(r'/admin/applications/cv/([^\s"\']+)', html)
    assert m is not None
    dl = client.get(f'/admin/applications/cv/{m.group(1)}')
    assert dl.status_code == 200
    assert dl.data.startswith(b'%PDF-1.7')
