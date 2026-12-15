from app import db
from common.utils import utcnow


class LegalDocument(db.Model):
    __tablename__ = 'legal_documents'
    __table_args__ = (
        db.UniqueConstraint('scope', 'product_id', 'doc_type', name='uq_legal_scope_product_type'),
    )

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), nullable=False, unique=True, index=True)
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.String(400), nullable=False, default='')
    scope = db.Column(db.String(20), nullable=False, default='company', index=True)  # company|product
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=True, index=True)
    doc_type = db.Column(db.String(48), nullable=False, index=True)  # privacy|terms|cookies|data-deletion|...
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    product = db.relationship('Product', lazy='selectin')
    versions = db.relationship(
        'LegalVersion',
        back_populates='document',
        cascade='all, delete-orphan',
        order_by='LegalVersion.id.desc()',
        lazy='selectin',
    )


class LegalVersion(db.Model):
    __tablename__ = 'legal_versions'
    __table_args__ = (
        db.UniqueConstraint('document_id', 'version', name='uq_legal_doc_version'),
    )

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(
        db.Integer,
        db.ForeignKey('legal_documents.id', ondelete='CASCADE'),
        nullable=False,
        index=True,
    )
    version = db.Column(db.String(32), nullable=False)
    effective_date = db.Column(db.String(32), nullable=True)  # YYYY-MM-DD
    content_md = db.Column(db.Text, nullable=False)
    change_summary = db.Column(db.String(400), nullable=False, default='')
    status = db.Column(db.String(20), nullable=False, default='draft', index=True)  # draft|published|archived
    published_at = db.Column(db.DateTime, nullable=True)
    published_by = db.Column(db.Integer, db.ForeignKey('admin_users.id', ondelete='SET NULL'), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    document = db.relationship('LegalDocument', back_populates='versions')
    publisher_user = db.relationship('AdminUser', lazy='selectin')
