import secrets

from flask import current_app

from common.utils import hash_ip, iso_utc, utcnow
from dao.content_dao import BlogDAO, DivisionDAO, JobDAO, MediaRedirectDAO, ProductDAO, SiteSettingDAO, TeamDAO
from dao.inbox_dao import InboxDAO
from dao.legal_dao import LegalDAO
from integrations.turnstile import TurnstileClient
from models.products import Product
from schema.public import (
    serialize_blog_detail,
    serialize_blog_summary,
    serialize_division_detail,
    serialize_division_summary,
    serialize_job_detail,
    serialize_job_summary,
    serialize_product_detail,
    serialize_product_summary,
    serialize_team_member,
)
from services.mail_service import MailService
from services.upload_service import UploadService


class PublicService:
    @staticmethod
    def get_site_payload() -> dict:
        s = SiteSettingDAO.get_singleton()
        divisions = DivisionDAO.list_all(visible_only=True)
        nav_divisions = []
        for div in divisions:
            div_products = ProductDAO.list_filtered(division_slug=div.slug, visible_only=True)[:4]
            nav_divisions.append({
                **serialize_division_summary(div),
                'top_products': [
                    {'slug': p.slug, 'name': p.name, 'status': p.status, 'tagline': p.tagline}
                    for p in div_products
                ],
                'product_count': len(ProductDAO.list_filtered(division_slug=div.slug, visible_only=True)),
            })

        return {
            'legal_name': s.legal_name,
            'brand_name': s.brand_name,
            'llpin': s.llpin,
            'incorporation_date': s.incorporation_date,
            'registered_address': s.registered_address,
            'city_for_jurisdiction': s.city_for_jurisdiction,
            'gstin': s.gstin,
            'designated_partners': s.designated_partners or [],
            'support_email': s.support_email,
            'press_email': s.press_email,
            'careers_email': s.careers_email,
            'privacy_email': s.privacy_email,
            'legal_email': s.legal_email,
            'security_email': s.security_email,
            'general_email': s.general_email,
            'grievance_officer_name': s.grievance_officer_name,
            'grievance_designation': s.grievance_designation,
            'grievance_email': s.grievance_email,
            'grievance_phone': s.grievance_phone,
            'grievance_address': s.grievance_address,
            'business_hours': s.business_hours,
            'socials': s.socials or {},
            'home_stats': s.home_stats or [],
            'announcement_banner': s.announcement_banner or {},
            'turnstile_site_key': current_app.config.get('TURNSTILE_SITE_KEY', ''),
            'open_jobs_count': len(JobDAO.list_open()),
            'divisions_nav': nav_divisions,
            'updated_at': iso_utc(s.updated_at),
        }

    @staticmethod
    def get_divisions_payload() -> list[dict]:
        divs = DivisionDAO.list_all(visible_only=True)
        out = []
        for div in divs:
            prods = ProductDAO.list_filtered(division_slug=div.slug, visible_only=True)
            out.append({
                **serialize_division_summary(div),
                'product_count': len(prods),
                'preview_products': [serialize_product_summary(p) for p in prods[:3]],
            })
        return out

    @staticmethod
    def get_division_detail_payload(slug: str) -> dict | None:
        div = DivisionDAO.get_by_slug(slug, visible_only=True)
        if not div:
            return None
        products = ProductDAO.list_filtered(division_slug=div.slug, visible_only=True)
        posts, _total = BlogDAO.list_published(page=1, per_page=3, division_id=div.id)
        return serialize_division_detail(div, products, related_posts=posts)

    @staticmethod
    def get_products_payload(
        division: str | None = None,
        featured: bool | None = None,
        platform: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        products = ProductDAO.list_filtered(
            division_slug=division,
            featured=featured,
            platform=platform,
            status=status,
            visible_only=True,
        )
        return [serialize_product_summary(p) for p in products]

    @staticmethod
    def product_legal_links(product: Product) -> dict:
        if product.legal_mode == 'external':
            return {
                'privacy': product.external_privacy_url,
                'terms': product.external_terms_url,
                'data_deletion': product.external_deletion_url,
                'support': f'/products/{product.slug}/support',
                'is_external': True,
            }
        return {
            'privacy': f'/legal/apps/{product.slug}/privacy',
            'terms': f'/legal/apps/{product.slug}/terms',
            'data_deletion': f'/legal/apps/{product.slug}/data-deletion',
            'support': f'/products/{product.slug}/support',
            'is_external': False,
        }

    @classmethod
    def get_product_detail_payload(cls, slug: str) -> dict | None:
        product = ProductDAO.get_by_slug(slug, visible_only=True)
        if not product:
            return None
        related = ProductDAO.related_in_division(product, limit=3)
        legal_links = cls.product_legal_links(product)
        return serialize_product_detail(product, related=related, legal_links=legal_links)

    @staticmethod
    def get_blog_list_payload(page: int = 1, per_page: int = 9, tag_slug: str | None = None) -> dict:
        items, total = BlogDAO.list_published(page=page, per_page=per_page, tag_slug=tag_slug)
        total_pages = max(1, (total + per_page - 1) // per_page)
        tags = BlogDAO.list_tags()
        return {
            'items': [serialize_blog_summary(p) for p in items],
            'tags': [{'slug': t.slug, 'name': t.name} for t in tags],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'total_pages': total_pages,
            },
        }

    @staticmethod
    def get_blog_post_payload(slug: str) -> dict | None:
        post = BlogDAO.get_published_by_slug(slug)
        if not post:
            return None
        related = BlogDAO.related_posts(post, limit=3)
        return serialize_blog_detail(post, related=related)

    @staticmethod
    def get_team_payload() -> list[dict]:
        return [serialize_team_member(m) for m in TeamDAO.list_visible()]

    @staticmethod
    def get_open_jobs_payload() -> list[dict]:
        return [serialize_job_summary(j) for j in JobDAO.list_open()]

    @staticmethod
    def get_job_detail_payload(slug: str) -> tuple[dict | None, str | None]:
        job = JobDAO.get_by_slug(slug)
        if not job or job.status == 'draft':
            return None, 'not_found'
        if job.status == 'closed':
            return None, 'closed'
        return serialize_job_detail(job), None

    @staticmethod
    def get_redirects_payload() -> list[dict]:
        items = MediaRedirectDAO.list_active_redirects()
        return [{'from_path': r.from_path, 'to_path': r.to_path, 'code': r.code} for r in items]

    @staticmethod
    def submit_contact(data: dict, client_ip_addr: str) -> tuple[dict | None, tuple[str, str, int] | None]:
        if (data.get('website_hp') or '').strip():
            # Honeypot triggered: accept silently without storing spam.
            return {'reference_code': 'RMN-IGNORED', 'status': 'received'}, None

        ok, err_msg = TurnstileClient.verify(data.get('turnstile_token'), remote_ip=client_ip_addr)
        if not ok:
            return None, ('captcha_failed', err_msg, 400)

        product = None
        if data.get('product_slug'):
            product = ProductDAO.get_by_slug(data['product_slug'].strip(), visible_only=True)

        extra = {}
        for field in ('request_type', 'jurisdiction', 'account_identifier'):
            val = (data.get(field) or '').strip()
            if val:
                extra[field] = val

        ref = f'RMN-{secrets.token_hex(4).upper()}'
        msg = InboxDAO.create_contact_message(
            reference_code=ref,
            enquiry_type=data['enquiry_type'].strip(),
            product_id=product.id if product else None,
            name=data['name'].strip(),
            email=data['email'].strip().lower(),
            subject=data['subject'].strip(),
            body=data['body'].strip(),
            extra=extra,
            ip_hash=hash_ip(client_ip_addr),
        )
        MailService.queue_contact_notifications(msg)
        return {
            'id': msg.id,
            'reference_code': msg.reference_code,
            'enquiry_type': msg.enquiry_type,
            'status': msg.status,
            'created_at': iso_utc(msg.created_at),
        }, None

    @staticmethod
    def submit_job_application(
        job_slug: str,
        form_data: dict,
        cv_file,
        client_ip_addr: str,
        user_agent: str,
    ) -> tuple[dict | None, tuple[str, str, int] | None]:
        if (form_data.get('website_hp') or '').strip():
            return {'id': 0, 'status': 'received'}, None

        job = JobDAO.get_by_slug(job_slug)
        if not job or job.status == 'draft':
            return None, ('not_found', 'Job posting not found.', 404)
        if job.status != 'open':
            return None, ('job_closed', 'This job posting is no longer accepting applications.', 410)

        ok, err_msg = TurnstileClient.verify(form_data.get('turnstile_token'), remote_ip=client_ip_addr)
        if not ok:
            return None, ('captcha_failed', err_msg, 400)

        cv_path, original_name = UploadService.save_private_cv(cv_file)
        applicant_doc = LegalDAO.get_company_by_slug('applicant-privacy')
        pub_ver = LegalDAO.current_published_version(applicant_doc) if applicant_doc else None
        policy_ver = pub_ver.version if pub_ver else 'draft'

        links = {}
        if form_data.get('linkedin_url'):
            links['linkedin'] = form_data['linkedin_url'].strip()
        if form_data.get('portfolio_url'):
            links['portfolio'] = form_data['portfolio_url'].strip()

        app_row = InboxDAO.create_application(
            job_id=job.id,
            name=form_data['name'].strip(),
            email=form_data['email'].strip().lower(),
            phone=(form_data.get('phone') or '').strip(),
            location=(form_data.get('location') or '').strip(),
            links=links,
            cv_path=cv_path,
            cv_original_name=original_name,
            cover_note=(form_data.get('cover_note') or '').strip(),
            consent_at=utcnow(),
            consent_policy_version=policy_ver,
            ip_hash=hash_ip(client_ip_addr),
            user_agent=(user_agent or '')[:300],
        )
        MailService.queue_application_notifications(
            app_row,
            admin_base_url=current_app.config.get('API_URL', 'https://api.ramanouse.com'),
        )
        return {
            'id': app_row.id,
            'job_slug': job.slug,
            'status': app_row.status,
            'created_at': iso_utc(app_row.created_at),
        }, None
