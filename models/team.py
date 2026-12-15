from app import db
from common.utils import utcnow


class TeamMember(db.Model):
    __tablename__ = 'team_members'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    slug = db.Column(db.String(120), nullable=False, unique=True, index=True)
    role = db.Column(db.String(160), nullable=False, default='')
    bio = db.Column(db.Text, nullable=False, default='')
    photo = db.Column(db.String(500), nullable=False, default='')
    links = db.Column(db.JSON, nullable=False, default=dict)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)
    show_on_site = db.Column(db.Boolean, nullable=False, default=False, index=True)
    is_author = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
