from app import db
from models.careers import Job


def test_healthz(client):
    resp = client.get('/healthz')
    assert resp.status_code == 200
    data = resp.get_json()
    assert data['status'] == 'ok'
    assert data['db'] == 'ok'


def test_public_read_endpoints_and_etag(client, seeded):
    site = client.get('/v1/site')
    assert site.status_code == 200
    assert site.headers.get('ETag')
    assert 'Cache-Control' in site.headers
    site_json = site.get_json()
    assert site_json['legal_name'] == 'Ramanouse Labs LLP'
    assert 'cv_retention_months' not in site_json
    assert len(site_json['divisions_nav']) == 5

    # Conditional 304 ETag
    not_modified = client.get('/v1/site', headers={'If-None-Match': site.headers['ETag']})
    assert not_modified.status_code == 304

    divs = client.get('/v1/divisions')
    assert divs.status_code == 200
    assert len(divs.get_json()['items']) == 5

    apps_div = client.get('/v1/divisions/apps')
    assert apps_div.status_code == 200
    # TMR mobile app cross-listed into Apps & Web
    assert any(p['slug'] == 'the-modern-reveal' for p in apps_div.get_json()['products'])

    prods = client.get('/v1/products?division=games&status=coming_soon')
    assert prods.status_code == 200
    slugs = {p['slug'] for p in prods.get_json()['items']}
    assert slugs == {'co-op-off-road', 'paper-trail'}

    tmr = client.get('/v1/products/the-modern-reveal')
    assert tmr.status_code == 200
    assert tmr.get_json()['legal_links']['is_external'] is True

    blog = client.get('/v1/blog')
    assert blog.status_code == 200
    assert blog.get_json()['pagination']['total'] == 3

    post = client.get('/v1/blog/introducing-ramanouse-labs')
    assert post.status_code == 200
    assert 'Ramanouse Labs LLP' in post.get_json()['body_md']

    redirects = client.get('/v1/redirects')
    assert redirects.status_code == 200
    assert any(r['from_path'] == '/legal/apps/kibbar/privacy' for r in redirects.get_json()['items'])

    app_ads = client.get('/v1/app-ads.txt')
    assert app_ads.status_code == 200
    assert app_ads.mimetype == 'text/plain'


def test_closed_job_returns_410(client, seeded):
    job = Job(
        slug='closed-role',
        title='Closed Role',
        department='Engineering',
        location='Remote',
        remote='remote',
        employment_type='FULL_TIME',
        status='closed',
    )
    db.session.add(job)
    db.session.commit()

    resp = client.get('/v1/jobs/closed-role')
    assert resp.status_code == 410
    assert resp.get_json()['error']['code'] == 'job_closed'
