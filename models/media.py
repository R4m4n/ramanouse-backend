from app import db
from common.utils import utcnow


class MediaAsset(db.Model):
    __tablename__ = 'media_assets'

    id = db.Column(db.Integer, primary_key=True)
    path = db.Column(db.String(500), nullable=False, unique=True)
    variants = db.Column(db.JSON, nullable=False, default=dict)  # {w400: ..., w800: ..., w1200: ...}
    mime = db.Column(db.String(64), nullable=False, default='image/webp')
    width = db.Column(db.Integer, nullable=False, default=0)
    height = db.Column(db.Integer, nullable=False, default=0)
    alt = db.Column(db.String(280), nullable=False, default='')
    uploaded_by = db.Column(db.Integer, db.ForeignKey('admin_users.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    uploader = db.relationship('AdminUser', lazy='selectin')


class Redirect(db.Model):
    __tablename__ = 'redirects'

    id = db.Column(db.Integer, primary_key=True)
    from_path = db.Column(db.String(255), nullable=False, unique=True, index=True)
    to_path = db.Column(db.String(500), nullable=False)
    code = db.Column(db.Integer, nullable=False, default=301)  # 301|308
    is_active = db.Column(db.Boolean, nullable=False, default=True, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
