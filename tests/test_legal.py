import pytest

from app import db
from dao.legal_dao import LegalDAO
from models.legal import LegalVersion
from services.legal_service import LegalService, UnresolvedPlaceholderError


def test_seeded_legal_docs_are_draft_and_fail_publish_without_settings(seeded, admin_user):
    doc = LegalDAO.get_company_by_slug('privacy')
    assert doc is not None
    ver = LegalDAO.latest_version(doc)
    assert ver.status == 'draft'

    # Publishing without filling site_settings MUST fail loudly!
    with pytest.raises(UnresolvedPlaceholderError) as exc:
        LegalService.publish_version(doc, ver, effective_date='2026-12-15', admin_user_id=admin_user.id)
    assert 'company.llpin' in exc.value.unresolved
    assert 'grievance.email' in exc.value.unresolved


def test_publish_legal_doc_and_version_history_diff(client, complete_settings, admin_user):
    doc = LegalDAO.get_company_by_slug('privacy')
    ver1 = LegalDAO.latest_version(doc)
    LegalService.publish_version(doc, ver1, effective_date='2026-12-15', admin_user_id=admin_user.id)

    resp = client.get('/v1/legal/privacy')
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload['status'] == 'published'
    assert payload['effective_date'] == '2026-12-15'
    assert 'TEST-LLPIN-001' in payload['content_md']
    assert '{{' not in payload['content_md']

    # Publish v2 and verify v1 archived + history diff present
    ver2 = LegalVersion(
        document_id=doc.id,
        version='2.0',
        content_md=ver1.content_md + '\n\n## 11. Addendum\n\nUpdated retention details.\n',
        change_summary='Added retention addendum.',
        status='draft',
    )
    db.session.add(ver2)
    db.session.commit()
    LegalService.publish_version(doc, ver2, effective_date='2026-12-20', admin_user_id=admin_user.id)

    hist = client.get('/v1/legal/privacy/history')
    assert hist.status_code == 200
    versions = hist.get_json()['versions']
    assert len(versions) == 2
    assert versions[0]['version'] == '2.0'
    assert versions[1]['status'] == 'archived'
    assert any(line['kind'] == 'add' for line in versions[0]['diff'])


def test_external_vs_hosted_app_legal_routes(client, complete_settings, admin_user):
    # External product (Kibbar) returns redirect descriptor
    ext_resp = client.get('/v1/legal/apps/kibbar/privacy')
    assert ext_resp.status_code == 200
    assert ext_resp.get_json()['redirect'] == 'https://kibbar.com/privacy'

    # Hosted product (Paper Trail) resolves data inventory & SDKs cleanly
    prod = complete_settings  # ensure fixture applied
    assert prod is not None
    pt = client.get('/v1/products/paper-trail').get_json()
    assert pt['has_accounts'] is True

    doc = LegalDAO.get_product_doc(pt['id'], 'privacy')
    ver = LegalDAO.latest_version(doc)
    LegalService.publish_version(doc, ver, effective_date='2026-12-15', admin_user_id=admin_user.id)

    hosted_resp = client.get('/v1/legal/apps/paper-trail/privacy')
    assert hosted_resp.status_code == 200
    md = hosted_resp.get_json()['content_md']
    assert 'Google Firebase Cloud Messaging (FCM)' in md
    assert 'TEST-LLPIN-001' in md
    assert '{{' not in md
