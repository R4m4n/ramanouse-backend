from datetime import timedelta
from io import BytesIO
from unittest.mock import patch

from app import db
from common.utils import utcnow
from models.careers import Job, JobApplication
from models.contact import ContactMessage
from models.jobs_queue import EmailJob
from services.retention_service import RetentionService


def test_contact_submission_validation(client, complete_settings):
    bad = client.post('/v1/contact', json={
        'enquiry_type': 'general',
        'name': 'Jane Doe',
        'email': 'jane@example.com',
        'subject': 'Hello',
        'body': 'Testing contact validation failure.',
        'consent': False,
    })
    assert bad.status_code == 422
    assert 'error' in bad.get_json()

    bad_griev = client.post('/v1/contact', json={
        'enquiry_type': 'grievance',
        'name': 'Jane Doe',
        'email': 'jane@example.com',
        'subject': 'Grievance test',
        'body': 'Testing grievance request type requirement.',
        'consent': True,
    })
    assert bad_griev.status_code == 422


def test_contact_submission_and_rate_limit(client, complete_settings):
    for idx in range(5):
        ok = client.post('/v1/contact', json={
            'enquiry_type': 'grievance',
            'request_type': 'deletion',
            'name': 'Jane Doe',
            'email': 'jane@example.com',
            'subject': f'Delete account #{idx}',
            'body': 'Please delete my stored records per DPDP.',
            'consent': True,
        })
        assert ok.status_code == 201
        assert ok.get_json()['reference_code'].startswith('RMN-')

    assert ContactMessage.query.count() == 5
    assert EmailJob.query.count() == 10

    limited = client.post('/v1/contact', json={
        'enquiry_type': 'general',
        'name': 'Jane Doe',
        'email': 'jane@example.com',
        'subject': 'Over limit',
        'body': 'Should trigger rate limiter.',
        'consent': True,
    })
    assert limited.status_code == 429
    assert limited.get_json()['error']['code'] == 'rate_limited'


def test_job_application_cv_magic_bytes_and_rate_limit(client, complete_settings):
    job = Job(
        slug='backend-engineer',
        title='Backend Engineer',
        department='Engineering',
        location='Bengaluru',
        remote='hybrid',
        employment_type='FULL_TIME',
        description_md='Build Flask & MySQL systems.',
        status='open',
        posted_at=utcnow(),
    )
    db.session.add(job)
    db.session.commit()

    # Fake PDF magic bytes -> rejected 422
    bad_file = client.post(
        '/v1/jobs/backend-engineer/apply',
        data={
            'name': 'Alex',
            'email': 'alex@example.com',
            'consent': 'true',
            'cv': (BytesIO(b'not-actually-a-pdf'), 'resume.pdf'),
        },
        content_type='multipart/form-data',
    )
    assert bad_file.status_code == 422
    assert bad_file.get_json()['error']['code'] == 'invalid_upload'

    # 2 more valid PDF headers hit the 3/hour limit total (1 + 2 = 3)
    pdf_bytes = b'%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n'
    for _ in range(2):
        ok = client.post(
            '/v1/jobs/backend-engineer/apply',
            data={
                'name': 'Alex Candidate',
                'email': 'alex@example.com',
                'location': 'Bengaluru',
                'consent': 'true',
                'cv': (BytesIO(pdf_bytes), 'resume.pdf'),
            },
            content_type='multipart/form-data',
        )
        assert ok.status_code == 201

    assert JobApplication.query.count() == 2

    # 4th attempt hits 3/hour limit
    limited = client.post(
        '/v1/jobs/backend-engineer/apply',
        data={
            'name': 'Alex Candidate',
            'email': 'alex@example.com',
            'consent': 'true',
            'cv': (BytesIO(pdf_bytes), 'resume.pdf'),
        },
        content_type='multipart/form-data',
    )
    assert limited.status_code == 429


def test_retention_cleanup_deletes_old_applications_and_anonymizes_messages(app, complete_settings):
    job = Job(slug='designer', title='Designer', status='open', posted_at=utcnow())
    db.session.add(job)
    db.session.commit()

    old_date = utcnow() - timedelta(days=400)
    old_app = JobApplication(
        job_id=job.id,
        name='Old Candidate',
        email='old@example.com',
        cv_path='missing.pdf',
        created_at=old_date,
    )
    old_msg = ContactMessage(
        reference_code='RMN-OLD123',
        enquiry_type='general',
        name='Old Sender',
        email='sender@example.com',
        subject='Old enquiry',
        body='Secret message text',
        created_at=utcnow() - timedelta(days=900),
    )
    db.session.add_all([old_app, old_msg])
    db.session.commit()

    summary = RetentionService.run_cleanup()
    assert summary['deleted_applications'] == 1
    assert summary['anonymized_messages'] == 1

    refreshed = db.session.get(ContactMessage, old_msg.id)
    assert refreshed.name == '[anonymized]'
    assert refreshed.anonymized_at is not None


def test_revalidate_client_posts_tags(app):
    from integrations.revalidate import RevalidateClient

    app.config['FRONTEND_URL'] = 'http://localhost:3000'
    app.config['REVALIDATE_SECRET'] = 'top-secret'
    with patch('integrations.revalidate.requests.post') as mock_post:
        mock_post.return_value.status_code = 200
        ok, _ = RevalidateClient.revalidate(['products', 'product:kibbar'])
        assert ok is True
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert args[0] == 'http://localhost:3000/api/revalidate'
        assert kwargs['headers']['x-revalidate-secret'] == 'top-secret'
        assert kwargs['json'] == {'tags': ['product:kibbar', 'products']}
