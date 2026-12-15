from app import db
from common.utils import utcnow


class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True)
    reference_code = db.Column(db.String(32), nullable=False, unique=True, index=True)
    # general|support|partnerships|press|careers|privacy|grievance|security
    enquiry_type = db.Column(db.String(40), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='SET NULL'), nullable=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    email = db.Column(db.String(191), nullable=False, index=True)
    subject = db.Column(db.String(240), nullable=False)
    body = db.Column(db.Text, nullable=False)
    extra = db.Column(db.JSON, nullable=False, default=dict)
    status = db.Column(db.String(24), nullable=False, default='new', index=True)  # new|in_progress|resolved
    assigned_to = db.Column(db.Integer, db.ForeignKey('admin_users.id', ondelete='SET NULL'), nullable=True)
    ip_hash = db.Column(db.String(64), nullable=False, default='')
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    anonymized_at = db.Column(db.DateTime, nullable=True)

    product = db.relationship('Product', lazy='selectin')
    assignee = db.relationship('AdminUser', lazy='selectin')
