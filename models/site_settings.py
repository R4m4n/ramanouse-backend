from app import db
from common.utils import utcnow


class SiteSetting(db.Model):
    __tablename__ = 'site_settings'

    id = db.Column(db.Integer, primary_key=True, default=1)
    legal_name = db.Column(db.String(200), nullable=False, default='Ramanouse Labs LLP')
    brand_name = db.Column(db.String(200), nullable=False, default='Ramanouse Labs')
    llpin = db.Column(db.String(64), nullable=False, default='')
    incorporation_date = db.Column(db.String(64), nullable=False, default='')
    registered_address = db.Column(db.Text, nullable=False, default='')
    city_for_jurisdiction = db.Column(db.String(120), nullable=False, default='')
    gstin = db.Column(db.String(64), nullable=False, default='')
    designated_partners = db.Column(db.JSON, nullable=False, default=list)

    support_email = db.Column(db.String(191), nullable=False, default='')
    press_email = db.Column(db.String(191), nullable=False, default='')
    careers_email = db.Column(db.String(191), nullable=False, default='')
    privacy_email = db.Column(db.String(191), nullable=False, default='')
    legal_email = db.Column(db.String(191), nullable=False, default='')
    security_email = db.Column(db.String(191), nullable=False, default='')
    general_email = db.Column(db.String(191), nullable=False, default='')

    grievance_officer_name = db.Column(db.String(160), nullable=False, default='')
    grievance_designation = db.Column(db.String(160), nullable=False, default='')
    grievance_email = db.Column(db.String(191), nullable=False, default='')
    grievance_phone = db.Column(db.String(64), nullable=False, default='')
    grievance_address = db.Column(db.Text, nullable=False, default='')
    business_hours = db.Column(db.String(200), nullable=False, default='')

    socials = db.Column(db.JSON, nullable=False, default=dict)
    home_stats = db.Column(db.JSON, nullable=False, default=list)
    app_ads_txt = db.Column(db.Text, nullable=False, default='')
    announcement_banner = db.Column(db.JSON, nullable=False, default=dict)

    cv_retention_months = db.Column(db.Integer, nullable=False, default=12)
    contact_anonymize_months = db.Column(db.Integer, nullable=False, default=24)

    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow, onupdate=utcnow)
