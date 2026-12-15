from app import db
from common.utils import utcnow


class ProductCrossListing(db.Model):
    __tablename__ = 'product_cross_listings'

    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), primary_key=True)
    division_id = db.Column(db.Integer, db.ForeignKey('divisions.id', ondelete='CASCADE'), primary_key=True)


class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(120), nullable=False, unique=True, index=True)
    name = db.Column(db.String(160), nullable=False)
    division_id = db.Column(db.Integer, db.ForeignKey('divisions.id', ondelete='RESTRICT'), nullable=False, index=True)
    tagline = db.Column(db.String(280), nullable=False, default='')
    short_description = db.Column(db.Text, nullable=False, default='')
    long_description_md = db.Column(db.Text, nullable=False, default='')

    logo = db.Column(db.String(500), nullable=False, default='')
    cover = db.Column(db.String(500), nullable=False, default='')
    # live|beta|coming_soon|retired
    status = db.Column(db.String(32), nullable=False, default='coming_soon', index=True)
    product_type = db.Column(db.String(32), nullable=False, default='web')  # web|mobile_app|game|saas|store|ai
    platforms = db.Column(db.JSON, nullable=False, default=list)

    website_url = db.Column(db.String(500), nullable=False, default='')
    play_store_url = db.Column(db.String(500), nullable=False, default='')
    app_store_url = db.Column(db.String(500), nullable=False, default='')
    other_links = db.Column(db.JSON, nullable=False, default=list)

    features = db.Column(db.JSON, nullable=False, default=list)  # [{title, desc, icon}]
    tech_tags = db.Column(db.JSON, nullable=False, default=list)
    launch_date = db.Column(db.String(40), nullable=False, default='')
    is_featured = db.Column(db.Boolean, nullable=False, default=False, index=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0, index=True)
    is_visible = db.Column(db.Boolean, nullable=False, default=True, index=True)

    legal_mode = db.Column(db.String(20), nullable=False, default='hosted')  # hosted|external
    external_privacy_url = db.Column(db.String(500), nullable=False, default='')
    external_terms_url = db.Column(db.String(500), nullable=False, default='')
    external_deletion_url = db.Column(db.String(500), nullable=False, default='')
    faq = db.Column(db.JSON, nullable=False, default=list)  # [{q, a}]

    # App privacy inventory flags (used to generate per-app privacy/terms/deletion templates)
    has_ads = db.Column(db.Boolean, nullable=False, default=False)
    has_iap = db.Column(db.Boolean, nullable=False, default=False)
    has_accounts = db.Column(db.Boolean, nullable=False, default=False)
    child_directed = db.Column(db.Boolean, nullable=False, default=False)
    uses_att = db.Column(db.Boolean, nullable=False, default=False)
    account_deletion_in_app = db.Column(db.Text, nullable=False, default='')
    account_deletion_web = db.Column(db.Text, nullable=False, default='')

    seo_title = db.Column(db.String(180), nullable=False, default='')
    seo_description = db.Column(db.String(320), nullable=False, default='')
    og_image = db.Column(db.String(500), nullable=False, default='')

    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    division = db.relationship('Division', back_populates='products')
    cross_divisions = db.relationship(
        'Division',
        secondary='product_cross_listings',
        lazy='selectin',
    )
    media = db.relationship(
        'ProductMedia',
        back_populates='product',
        cascade='all, delete-orphan',
        order_by='ProductMedia.sort_order.asc(), ProductMedia.id.asc()',
        lazy='selectin',
    )
    data_inventory = db.relationship(
        'ProductDataInventory',
        back_populates='product',
        cascade='all, delete-orphan',
        order_by='ProductDataInventory.sort_order.asc(), ProductDataInventory.id.asc()',
        lazy='selectin',
    )
    sdks = db.relationship(
        'ProductSdk',
        back_populates='product',
        cascade='all, delete-orphan',
        order_by='ProductSdk.sort_order.asc(), ProductSdk.id.asc()',
        lazy='selectin',
    )


class ProductMedia(db.Model):
    __tablename__ = 'product_media'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    type = db.Column(db.String(24), nullable=False, default='screenshot')  # screenshot|video
    url = db.Column(db.String(500), nullable=False)
    alt = db.Column(db.String(280), nullable=False, default='')
    device_frame = db.Column(db.String(32), nullable=False, default='browser')  # phone|browser|none
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)

    product = db.relationship('Product', back_populates='media')


class ProductDataInventory(db.Model):
    __tablename__ = 'product_data_inventory'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    data_category = db.Column(db.String(100), nullable=False)
    data_type = db.Column(db.String(140), nullable=False)
    collected = db.Column(db.Boolean, nullable=False, default=True)
    shared = db.Column(db.Boolean, nullable=False, default=False)
    optional = db.Column(db.Boolean, nullable=False, default=False)
    ephemeral = db.Column(db.Boolean, nullable=False, default=False)
    purpose = db.Column(db.JSON, nullable=False, default=list)
    retention = db.Column(db.String(240), nullable=False, default='')
    notes = db.Column(db.Text, nullable=False, default='')
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    product = db.relationship('Product', back_populates='data_inventory')


class ProductSdk(db.Model):
    __tablename__ = 'product_sdks'

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id', ondelete='CASCADE'), nullable=False, index=True)
    name = db.Column(db.String(140), nullable=False)
    purpose = db.Column(db.String(280), nullable=False, default='')
    privacy_url = db.Column(db.String(500), nullable=False, default='')
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    product = db.relationship('Product', back_populates='sdks')
