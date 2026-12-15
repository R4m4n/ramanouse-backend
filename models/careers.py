from app import db
from common.utils import utcnow


class Job(db.Model):
    __tablename__ = 'jobs'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(140), nullable=False, unique=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    division_id = db.Column(db.Integer, db.ForeignKey('divisions.id', ondelete='SET NULL'), nullable=True, index=True)
    department = db.Column(db.String(120), nullable=False, default='Engineering')
    location = db.Column(db.String(160), nullable=False, default='India')
    remote = db.Column(db.String(20), nullable=False, default='remote')  # onsite|hybrid|remote
    employment_type = db.Column(db.String(32), nullable=False, default='FULL_TIME')

    description_md = db.Column(db.Text, nullable=False, default='')
    responsibilities_md = db.Column(db.Text, nullable=False, default='')
    requirements_md = db.Column(db.Text, nullable=False, default='')

    salary_min = db.Column(db.Integer, nullable=True)
    salary_max = db.Column(db.Integer, nullable=True)
    salary_currency = db.Column(db.String(12), nullable=False, default='INR')

    status = db.Column(db.String(20), nullable=False, default='draft', index=True)  # draft|open|closed
    posted_at = db.Column(db.DateTime, nullable=True, index=True)
    valid_through = db.Column(db.String(32), nullable=True)  # YYYY-MM-DD
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    division = db.relationship('Division', lazy='selectin')
    applications = db.relationship('JobApplication', back_populates='job', cascade='all, delete-orphan')


class JobApplication(db.Model):
    __tablename__ = 'job_applications'

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id', ondelete='CASCADE'), nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False)
    email = db.Column(db.String(191), nullable=False, index=True)
    phone = db.Column(db.String(40), nullable=False, default='')
    location = db.Column(db.String(160), nullable=False, default='')
    links = db.Column(db.JSON, nullable=False, default=dict)
    cv_path = db.Column(db.String(500), nullable=False)
    cv_original_name = db.Column(db.String(255), nullable=False, default='')
    cover_note = db.Column(db.Text, nullable=False, default='')
    consent_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    consent_policy_version = db.Column(db.String(32), nullable=False, default='draft')
    # new|reviewing|shortlisted|rejected|hired
    status = db.Column(db.String(24), nullable=False, default='new', index=True)
    ip_hash = db.Column(db.String(64), nullable=False, default='')
    user_agent = db.Column(db.String(300), nullable=False, default='')
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    job = db.relationship('Job', back_populates='applications')
