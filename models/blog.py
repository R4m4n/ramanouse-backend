from app import db
from common.utils import utcnow


class BlogPostTag(db.Model):
    __tablename__ = 'blog_post_tags'

    post_id = db.Column(db.Integer, db.ForeignKey('blog_posts.id', ondelete='CASCADE'), primary_key=True)
    tag_id = db.Column(db.Integer, db.ForeignKey('blog_tags.id', ondelete='CASCADE'), primary_key=True)


class BlogTag(db.Model):
    __tablename__ = 'blog_tags'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(80), nullable=False, unique=True, index=True)
    name = db.Column(db.String(80), nullable=False)


class BlogPost(db.Model):
    __tablename__ = 'blog_posts'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(160), nullable=False, unique=True, index=True)
    title = db.Column(db.String(240), nullable=False)
    excerpt = db.Column(db.Text, nullable=False, default='')
    body_md = db.Column(db.Text, nullable=False, default='')
    cover = db.Column(db.String(500), nullable=False, default='')
    author_id = db.Column(db.Integer, db.ForeignKey('team_members.id', ondelete='SET NULL'), nullable=True, index=True)
    division_id = db.Column(db.Integer, db.ForeignKey('divisions.id', ondelete='SET NULL'), nullable=True, index=True)

    status = db.Column(db.String(20), nullable=False, default='draft', index=True)  # draft|scheduled|published
    published_at = db.Column(db.DateTime, nullable=True, index=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    reading_minutes = db.Column(db.Integer, nullable=False, default=1)
    is_featured = db.Column(db.Boolean, nullable=False, default=False, index=True)

    seo_title = db.Column(db.String(180), nullable=False, default='')
    seo_description = db.Column(db.String(320), nullable=False, default='')
    og_image = db.Column(db.String(500), nullable=False, default='')
    canonical_url = db.Column(db.String(500), nullable=False, default='')

    author = db.relationship('TeamMember', lazy='selectin')
    division = db.relationship('Division', lazy='selectin')
    tags = db.relationship('BlogTag', secondary='blog_post_tags', lazy='selectin')
