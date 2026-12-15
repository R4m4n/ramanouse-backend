from app import db
from common.utils import utcnow


class Division(db.Model):
    __tablename__ = 'divisions'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), nullable=False, unique=True, index=True)
    name = db.Column(db.String(120), nullable=False)
    tagline = db.Column(db.String(280), nullable=False, default='')
    description_md = db.Column(db.Text, nullable=False, default='')
    number_label = db.Column(db.String(16), nullable=False, default='01')
    icon = db.Column(db.String(64), nullable=False, default='layers')
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)
    is_visible = db.Column(db.Boolean, nullable=False, default=True, index=True)

    seo_title = db.Column(db.String(180), nullable=False, default='')
    seo_description = db.Column(db.String(320), nullable=False, default='')
    og_image = db.Column(db.String(500), nullable=False, default='')

    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    products = db.relationship('Product', back_populates='division', lazy='selectin')
