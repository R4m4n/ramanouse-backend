import difflib
import re

from app import db
from common.utils import iso_utc, utcnow
from dao.content_dao import SiteSettingDAO
from dao.legal_dao import LegalDAO
from models.legal import LegalDocument, LegalVersion
from models.products import Product
from models.site_settings import SiteSetting

PLACEHOLDER_PATTERN = re.compile(r'\{\{\s*([a-zA-Z0-9_.]+)\s*\}\}')


class UnresolvedPlaceholderError(ValueError):
    def __init__(self, unresolved: list[str]):
        self.unresolved = sorted(set(unresolved))
        super().__init__(f'Unresolved legal placeholders: {", ".join(self.unresolved)}')


class LegalService:
    @staticmethod
    def _product_inventory_markdown(product: Product) -> str:
        rows = product.data_inventory or []
        if not rows:
            return (
                'No personal data is collected directly by the app beyond essential technical logs '
                'and platform-level crash diagnostics described in this policy.'
            )
        lines = [
            '| Category | Data Type | Collected | Shared | Optional | Ephemeral | Purpose | Retention |',
            '|---|---|---|---|---|---|---|---|',
        ]
        for item in rows:
            purposes = ', '.join(item.purpose or []) or 'App functionality'
            lines.append(
                f'| {item.data_category} | {item.data_type} | '
                f'{"Yes" if item.collected else "No"} | '
                f'{"Yes" if item.shared else "No"} | '
                f'{"Yes" if item.optional else "No"} | '
                f'{"Yes" if item.ephemeral else "No"} | '
                f'{purposes} | {item.retention or "Only as long as needed"} |'
            )
        return '\n'.join(lines)

    @staticmethod
    def _product_sdks_markdown(product: Product) -> str:
        sdks = product.sdks or []
        if not sdks:
            return '- No third-party advertising, analytics, or social sign-in SDKs are integrated in this release.'
        lines = []
        for sdk in sdks:
            link = f' ([Privacy Policy]({sdk.privacy_url}))' if sdk.privacy_url else ''
            lines.append(f'- **{sdk.name}** — {sdk.purpose}{link}')
        return '\n'.join(lines)

    @staticmethod
    def _product_ads_section(product: Product) -> str:
        if not product.has_ads:
            return (
                f'{product.name} does **not** currently display third-party behavioral advertisements or use '
                'advertising identifiers for ad targeting.'
            )
        att_note = (
            ' On iOS devices, we display the Apple App Tracking Transparency (ATT) prompt before accessing the IDFA.'
            if product.uses_att
            else ''
        )
        return (
            f'{product.name} may display advertising (such as optional rewarded video placements). Where required by '
            'applicable law (including GDPR/UK GDPR), we request consent through a Google UMP / IAB-compliant consent '
            f'dialog before serving personalized ads.{att_note}'
        )

    @staticmethod
    def _product_iap_section(product: Product) -> str:
        if not product.has_iap:
            return f'{product.name} does not offer in-app purchases or virtual currency.'
        return (
            f'{product.name} may offer optional in-app purchases (such as cosmetic items) processed exclusively by '
            'Apple App Store or Google Play Billing. We never receive or store your payment card details. '
            'Virtual items have no monetary value outside the app and are governed by the respective store '
            'refund policies.'
        )

    @staticmethod
    def _product_accounts_section(product: Product) -> str:
        if not product.has_accounts:
            return (
                f'{product.name} does not require creating a standalone Ramanouse account. Local saves remain on your '
                'device unless you opt in to platform cloud backup (iCloud / Google Play Games).'
            )
        return (
            f'{product.name} uses user accounts (for example Apple Sign-In, Google Sign-In, or guest tokens) to store '
            'progression, match state, and multiplayer identity.'
        )

    @staticmethod
    def _product_children_section(product: Product) -> str:
        if product.child_directed:
            return (
                f'{product.name} is designed for a general or younger audience and complies with COPPA (US), '
                'Google Play Families Policy, and India DPDP Act 2023 verifiable parental consent rules.'
            )
        return (
            f'{product.name} is not directed at children under 13 (or under 18 in India without verifiable parental '
            'consent under the DPDP Act 2023). If we learn a child has provided personal data without required '
            'consent, we will promptly delete it upon notice to {{privacy.email}}.'
        )

    @classmethod
    def _placeholder_map(
        cls,
        settings: SiteSetting,
        product: Product | None = None,
        version: LegalVersion | None = None,
    ) -> dict[str, str]:
        grievance_addr = (settings.grievance_address or settings.registered_address or '').strip()
        grievance_email = (settings.grievance_email or settings.privacy_email or '').strip()
        support_email = (settings.support_email or settings.general_email or '').strip()
        privacy_email = (settings.privacy_email or grievance_email or '').strip()
        legal_email = (settings.legal_email or privacy_email or '').strip()
        press_email = (settings.press_email or settings.general_email or '').strip()
        careers_email = (settings.careers_email or settings.general_email or '').strip()
        security_email = (settings.security_email or settings.general_email or '').strip()
        general_email = (settings.general_email or support_email or '').strip()

        mapping = {
            'company.legal_name': (settings.legal_name or '').strip(),
            'company.brand_name': (settings.brand_name or '').strip(),
            'company.llpin': (settings.llpin or '').strip(),
            'company.incorporation_date': (settings.incorporation_date or '').strip(),
            'company.address': (settings.registered_address or '').strip(),
            'company.jurisdiction_city': (settings.city_for_jurisdiction or '').strip(),
            'company.gstin': (settings.gstin or '').strip(),
            'company.business_hours': (settings.business_hours or '').strip(),
            'grievance.name': (settings.grievance_officer_name or '').strip(),
            'grievance.designation': (settings.grievance_designation or '').strip(),
            'grievance.email': grievance_email,
            'grievance.phone': (settings.grievance_phone or '').strip(),
            'grievance.address': grievance_addr,
            'support.email': support_email,
            'privacy.email': privacy_email,
            'legal.email': legal_email,
            'press.email': press_email,
            'careers.email': careers_email,
            'security.email': security_email,
            'general.email': general_email,
            'doc.effective_date': (version.effective_date if version and version.effective_date else '').strip(),
            'doc.version': (version.version if version and version.version else '').strip(),
        }

        if product is not None:
            mapping.update({
                'product.name': (product.name or '').strip(),
                'product.slug': (product.slug or '').strip(),
                'product.tagline': (product.tagline or '').strip(),
                'product.platforms': ', '.join(product.platforms or ['Mobile']),
                'product.support_url': f'https://ramanouse.com/products/{product.slug}/support',
                'product.deletion_in_app': (
                    product.account_deletion_in_app
                    or 'Open Settings -> Account -> Delete Account inside the app (when accounts are enabled).'
                ).strip(),
                'product.deletion_web': (
                    product.account_deletion_web
                    or (
                        f'Submit a deletion request via https://ramanouse.com/contact '
                        f'(select "Legal / privacy request" for {product.name}) or email {{privacy.email}}.'
                    )
                ).strip(),
                'product.data_inventory_table': cls._product_inventory_markdown(product),
                'product.sdks_list': cls._product_sdks_markdown(product),
                'product.ads_section': cls._product_ads_section(product),
                'product.iap_section': cls._product_iap_section(product),
                'product.accounts_section': cls._product_accounts_section(product),
                'product.children_section': cls._product_children_section(product),
            })

        return mapping

    @classmethod
    def resolve_placeholders(
        cls,
        content_md: str,
        settings: SiteSetting | None = None,
        product: Product | None = None,
        version: LegalVersion | None = None,
    ) -> tuple[str, list[str]]:
        if settings is None:
            settings = SiteSettingDAO.get_singleton()
        mapping = cls._placeholder_map(settings, product=product, version=version)
        unresolved: list[str] = []

        text = content_md or ''
        # Run up to two passes so generated product blocks referencing {{privacy.email}} also resolve cleanly.
        for _ in range(2):
            def _replace(match):
                key = match.group(1)
                val = mapping.get(key)
                if not val:
                    unresolved.append(key)
                    return match.group(0)
                return val

            text = PLACEHOLDER_PATTERN.sub(_replace, text)

        return text, sorted(set(unresolved))

    @classmethod
    def resolve_strict(
        cls,
        content_md: str,
        settings: SiteSetting | None = None,
        product: Product | None = None,
        version: LegalVersion | None = None,
    ) -> str:
        resolved, unresolved = cls.resolve_placeholders(content_md, settings=settings, product=product, version=version)
        if unresolved:
            raise UnresolvedPlaceholderError(unresolved)
        return resolved

    @staticmethod
    def compute_diff(
        old_text: str,
        new_text: str,
        old_label: str = 'previous',
        new_label: str = 'current',
    ) -> list[dict]:
        diff_lines = list(
            difflib.unified_diff(
                (old_text or '').splitlines(),
                (new_text or '').splitlines(),
                fromfile=old_label,
                tofile=new_label,
                lineterm='',
            )
        )
        structured = []
        for line in diff_lines:
            if line.startswith('+++') or line.startswith('---') or line.startswith('@@'):
                kind = 'meta'
            elif line.startswith('+'):
                kind = 'add'
            elif line.startswith('-'):
                kind = 'del'
            else:
                kind = 'ctx'
            structured.append({'kind': kind, 'line': line})
        return structured

    @staticmethod
    def build_app_legal_markdown(product: Product, doc_type: str) -> str:
        if doc_type == 'privacy':
            return (
                '# Privacy Policy — {{product.name}}\n\n'
                '**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})  \n'
                '**Registered Office:** {{company.address}}  \n'
                '**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}\n\n'
                '## 1. Overview\n\n'
                '{{product.name}} is developed and published by {{company.legal_name}} ("we", "us", "our"). '
                'This Privacy Policy describes how {{product.name}} collects, uses, shares, and retains data on '
                '{{product.platforms}}, in alignment with the Google Play Data Safety disclosures, Apple App Privacy '
                'requirements, India Digital Personal Data Protection Act, 2023 (DPDP Act), EU/UK GDPR, '
                'and US privacy laws (CCPA/CPRA, COPPA).\n\n'
                '## 2. Data Collected & App Privacy Inventory\n\n'
                '{{product.data_inventory_table}}\n\n'
                '## 3. Accounts & Gameplay Data\n\n'
                '{{product.accounts_section}}\n\n'
                '## 4. Advertising & Consent\n\n'
                '{{product.ads_section}}\n\n'
                '## 5. In-App Purchases\n\n'
                '{{product.iap_section}}\n\n'
                '## 6. Third-Party SDKs & Service Providers\n\n'
                '{{product.sdks_list}}\n\n'
                '## 7. Children & Age Restrictions\n\n'
                '{{product.children_section}}\n\n'
                '## 8. Data Deletion & Your Rights\n\n'
                '- **In-App Deletion:** {{product.deletion_in_app}}\n'
                '- **Web / Email Request:** {{product.deletion_web}}\n\n'
                'You may request access, correction, erasure, portability, or withdraw consent by contacting '
                '{{privacy.email}}. '
                'Under India\'s IT Rules 2021 and DPDP Act 2023, you may also escalate to our Grievance Officer.\n\n'
                '## 9. Grievance Officer & Contact\n\n'
                '- **Grievance Officer:** {{grievance.name}} ({{grievance.designation}})\n'
                '- **Email:** {{grievance.email}}\n'
                '- **Support Email:** {{support.email}}\n'
                '- **Address:** {{grievance.address}}\n'
                '- **Support Page:** {{product.support_url}}\n'
            )
        if doc_type == 'terms':
            return (
                '# Terms of Use / EULA — {{product.name}}\n\n'
                '**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})  \n'
                '**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}\n\n'
                '## 1. Agreement to Terms\n\n'
                'By downloading, installing, or using {{product.name}}, you agree to these Terms of Use with '
                '{{company.legal_name}} ("we", "us"). If you downloaded {{product.name}} from the Apple App Store, '
                'Apple is not a party to this agreement and has no obligation to provide maintenance or support.\n\n'
                '## 2. Licence & Permitted Use\n\n'
                'We grant you a limited, non-exclusive, non-transferable, revocable licence to use {{product.name}} '
                'for personal, non-commercial entertainment on supported devices ({{product.platforms}}). '
                'You agree not to reverse engineer, cheat, exploit multiplayer sessions, or disrupt other users.\n\n'
                '## 3. Accounts & Conduct\n\n'
                '{{product.accounts_section}}\n\n'
                '## 4. In-App Purchases & Virtual Items\n\n'
                '{{product.iap_section}}\n\n'
                '## 5. Advertising\n\n'
                '{{product.ads_section}}\n\n'
                '## 6. Intellectual Property\n\n'
                'All trademarks, game assets, code, and content in {{product.name}} belong to {{company.legal_name}} '
                'or its licensors.\n\n'
                '## 7. Disclaimers & Limitation of Liability\n\n'
                '{{product.name}} is provided "as is" and "as available". To the maximum extent permitted by law, '
                '{{company.legal_name}} disclaims implied warranties and limits liability to the amount you paid us '
                'for {{product.name}} in the preceding 12 months (or INR 1,000 if free).\n\n'
                '## 8. Governing Law & Support\n\n'
                'These Terms are governed by the laws of India, subject to the exclusive jurisdiction of courts in '
                '{{company.jurisdiction_city}}. Support inquiries: {{support.email}} or {{product.support_url}}.\n'
            )
        # data-deletion
        return (
            '# Account & Data Deletion — {{product.name}}\n\n'
            '**Operator:** {{company.legal_name}} (LLPIN: {{company.llpin}})  \n'
            '**Effective Date:** {{doc.effective_date}} | **Version:** {{doc.version}}\n\n'
            '## 1. How to Delete Your Data\n\n'
            '### In-App Deletion Path\n'
            '{{product.deletion_in_app}}\n\n'
            '### Web Request Path\n'
            '{{product.deletion_web}}\n\n'
            '## 2. What Is Deleted vs Retained\n\n'
            '{{product.data_inventory_table}}\n\n'
            'Upon verified deletion request, active profile records, authentication tokens, and push device tokens are '
            'deleted within 30 days. Automated encrypted backups purge automatically on their scheduled expiry cycle. '
            'Transaction records required by tax or statutory law are retained only for the mandatory period.\n\n'
            '## 3. Contact\n\n'
            '- **Privacy Contact:** {{privacy.email}}\n'
            '- **Grievance Officer:** {{grievance.name}} ({{grievance.email}})\n'
            '- **Product Support:** {{product.support_url}}\n'
        )

    @classmethod
    def serialize_hub(cls) -> dict:
        company_docs = LegalDAO.list_company_documents()
        company_list = []
        for doc in company_docs:
            pub = LegalDAO.current_published_version(doc)
            latest = LegalDAO.latest_version(doc)
            company_list.append({
                'slug': doc.slug,
                'title': doc.title,
                'summary': doc.summary,
                'doc_type': doc.doc_type,
                'url': f'/legal/{doc.slug}',
                'status': 'published' if pub else (latest.status if latest else 'draft'),
                'version': pub.version if pub else (latest.version if latest else None),
                'effective_date': pub.effective_date if pub else None,
                'published_at': iso_utc(pub.published_at) if pub else None,
            })

        products = Product.query.filter(Product.is_visible.is_(True)).order_by(Product.sort_order.asc()).all()
        product_list = []
        for prod in products:
            if prod.legal_mode == 'external':
                docs_map = {
                    'privacy': {'mode': 'external', 'url': prod.external_privacy_url, 'status': 'external'},
                    'terms': {'mode': 'external', 'url': prod.external_terms_url, 'status': 'external'},
                    'data-deletion': {'mode': 'external', 'url': prod.external_deletion_url, 'status': 'external'},
                }
            else:
                docs_map = {}
                for dt in ('privacy', 'terms', 'data-deletion'):
                    doc = LegalDAO.get_product_doc(prod.id, dt)
                    pub = LegalDAO.current_published_version(doc) if doc else None
                    latest = LegalDAO.latest_version(doc) if doc else None
                    docs_map[dt] = {
                        'mode': 'hosted',
                        'url': f'/legal/apps/{prod.slug}/{dt}',
                        'status': 'published' if pub else (latest.status if latest else 'draft'),
                        'version': pub.version if pub else (latest.version if latest else None),
                        'effective_date': pub.effective_date if pub else None,
                    }
            product_list.append({
                'product_slug': prod.slug,
                'product_name': prod.name,
                'legal_mode': prod.legal_mode,
                'support_url': f'/products/{prod.slug}/support',
                'docs': docs_map,
            })

        return {'company_documents': company_list, 'product_documents': product_list}

    @classmethod
    def get_public_document_payload(
        cls,
        doc: LegalDocument,
        version_str: str | None = None,
    ) -> tuple[dict | None, str | None]:
        settings = SiteSettingDAO.get_singleton()
        product = doc.product if doc.scope == 'product' else None
        if version_str:
            ver = LegalDAO.get_version(doc, version_str)
            if not ver or ver.status == 'draft':
                return None, 'not_found'
        else:
            ver = LegalDAO.current_published_version(doc)

        if not ver:
            latest = LegalDAO.latest_version(doc)
            return {
                'slug': doc.slug,
                'title': doc.title,
                'summary': doc.summary,
                'scope': doc.scope,
                'doc_type': doc.doc_type,
                'product': {'slug': product.slug, 'name': product.name} if product else None,
                'status': 'draft',
                'version': latest.version if latest else None,
                'effective_date': None,
                'published_at': None,
                'content_md': '',
                'change_summary': '',
                'history_count': 0,
            }, None

        resolved_md = cls.resolve_strict(ver.content_md, settings=settings, product=product, version=ver)
        history = LegalDAO.version_history(doc)
        return {
            'slug': doc.slug,
            'title': doc.title,
            'summary': doc.summary,
            'scope': doc.scope,
            'doc_type': doc.doc_type,
            'product': {'slug': product.slug, 'name': product.name} if product else None,
            'status': ver.status,
            'version': ver.version,
            'effective_date': ver.effective_date,
            'published_at': iso_utc(ver.published_at),
            'updated_at': iso_utc(ver.published_at or ver.created_at),
            'change_summary': ver.change_summary,
            'content_md': resolved_md,
            'history_count': len(history),
        }, None

    @classmethod
    def get_history_payload(cls, doc: LegalDocument) -> dict:
        settings = SiteSettingDAO.get_singleton()
        product = doc.product if doc.scope == 'product' else None
        versions = LegalDAO.version_history(doc)
        items = []
        for idx, ver in enumerate(versions):
            resolved = cls.resolve_strict(ver.content_md, settings=settings, product=product, version=ver)
            prev_resolved = ''
            if idx + 1 < len(versions):
                prev_ver = versions[idx + 1]
                prev_resolved = cls.resolve_strict(
                    prev_ver.content_md,
                    settings=settings,
                    product=product,
                    version=prev_ver,
                )
            items.append({
                'version': ver.version,
                'status': ver.status,
                'effective_date': ver.effective_date,
                'published_at': iso_utc(ver.published_at),
                'change_summary': ver.change_summary,
                'content_md': resolved,
                'diff': cls.compute_diff(
                    prev_resolved,
                    resolved,
                    old_label=versions[idx + 1].version if idx + 1 < len(versions) else 'initial',
                    new_label=ver.version,
                ),
            })
        return {
            'slug': doc.slug,
            'title': doc.title,
            'scope': doc.scope,
            'doc_type': doc.doc_type,
            'versions': items,
        }

    @classmethod
    def publish_version(
        cls,
        doc: LegalDocument,
        version: LegalVersion,
        effective_date: str,
        admin_user_id: int | None,
    ) -> LegalVersion:
        settings = SiteSettingDAO.get_singleton()
        product = doc.product if doc.scope == 'product' else None
        version.effective_date = (effective_date or '').strip()
        # Fails with UnresolvedPlaceholderError if any {{...}} field is missing or empty!
        cls.resolve_strict(version.content_md, settings=settings, product=product, version=version)

        for existing in doc.versions:
            if existing.id != version.id and existing.status == 'published':
                existing.status = 'archived'

        version.status = 'published'
        version.published_at = utcnow()
        version.published_by = admin_user_id
        db.session.commit()
        return version

    @classmethod
    def list_unresolved_documents(cls) -> list[dict]:
        settings = SiteSettingDAO.get_singleton()
        issues = []
        for doc in LegalDAO.list_all_documents():
            ver = LegalDAO.current_published_version(doc) or LegalDAO.latest_version(doc)
            if not ver:
                continue
            product = doc.product if doc.scope == 'product' else None
            _, missing = cls.resolve_placeholders(ver.content_md, settings=settings, product=product, version=ver)
            if missing:
                issues.append({
                    'document_id': doc.id,
                    'slug': doc.slug,
                    'title': doc.title,
                    'status': ver.status,
                    'missing': missing,
                })
        return issues
