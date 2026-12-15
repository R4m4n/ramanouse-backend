from flask_login import UserMixin

from app import db
from common.utils import utcnow


class AdminUser(UserMixin, db.Model):
    __tablename__ = 'admin_users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(191), nullable=False, unique=True, index=True)
    full_name = db.Column(db.String(160), nullable=False, default='')
    password_hash = db.Column(db.String(300), nullable=False)
    totp_secret = db.Column(db.String(64), nullable=False, default='')
    totp_enabled = db.Column(db.Boolean, nullable=False, default=False)
    role = db.Column(db.String(24), nullable=False, default='editor')  # owner|editor
    failed_login_count = db.Column(db.Integer, nullable=False, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    last_login_at = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    def get_id(self) -> str:
        return str(self.id)


class AuditLog(db.Model):
    __tablename__ = 'audit_log'

    id = db.Column(db.Integer, primary_key=True)
    admin_user_id = db.Column(
        db.Integer,
        db.ForeignKey('admin_users.id', ondelete='SET NULL'),
        nullable=True,
        index=True,
    )
    action = db.Column(db.String(64), nullable=False, index=True)
    entity = db.Column(db.String(64), nullable=False, index=True)
    entity_id = db.Column(db.String(64), nullable=False, default='')
    diff = db.Column(db.JSON, nullable=False, default=dict)
    ip_address = db.Column(db.String(64), nullable=False, default='')
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)

    admin_user = db.relationship('AdminUser', lazy='selectin')
