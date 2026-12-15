from app import db
from common.utils import utcnow


class EmailJob(db.Model):
    __tablename__ = 'email_jobs'

    id = db.Column(db.Integer, primary_key=True)
    to_email = db.Column(db.String(191), nullable=False, index=True)
    to_name = db.Column(db.String(160), nullable=False, default='')
    reply_to = db.Column(db.String(191), nullable=False, default='')
    subject = db.Column(db.String(280), nullable=False)
    html_body = db.Column(db.Text, nullable=False)
    text_body = db.Column(db.Text, nullable=False, default='')
    tags = db.Column(db.JSON, nullable=False, default=list)
    status = db.Column(db.String(20), nullable=False, default='pending', index=True)  # pending|sent|failed
    attempts = db.Column(db.Integer, nullable=False, default=0)
    last_error = db.Column(db.Text, nullable=False, default='')
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
    sent_at = db.Column(db.DateTime, nullable=True)
