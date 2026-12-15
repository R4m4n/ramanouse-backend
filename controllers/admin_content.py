import json
from datetime import datetime

import markdown
from flask import abort, flash, redirect, render_template, request, url_for

from app import db
from common.utils import estimate_reading_minutes, slugify, utcnow
from controllers.admin_helpers import admin_bp, admin_required, audit_and_revalidate
from dao.content_dao import (
    BlogDAO,
    DivisionDAO,
    MediaRedirectDAO,
    ProductDAO,
    SiteSettingDAO,
    TeamDAO,
)
from dao.legal_dao import LegalDAO
from models.blog import BlogPost, BlogTag
from models.divisions import Division
from models.legal import LegalVersion
from models.products import Product, ProductDataInventory, ProductMedia, ProductSdk
from models.team import TeamMember
from services.legal_service import LegalService, UnresolvedPlaceholderError
from services.upload_service import UploadService, UploadValidationError


def _parse_json_field(raw: str, default):
    raw = (raw or '').strip()
    if not raw:
        return default
    return json.loads(raw)


def _render_md_preview(text: str) -> str:
    import bleach

    html = markdown.markdown(text or '', extensions=['tables', 'fenced_code'])
    allowed_tags = list(bleach.sanitizer.ALLOWED_TAGS) + [
        'p', 'h1', 'h2', 'h3', 'h4', 'pre', 'code', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'hr', 'br',
    ]
    return bleach.clean(html, tags=allowed_tags, attributes={'a': ['href', 'title']}, strip=True)


@admin_bp.route('/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    s = SiteSettingDAO.get_singleton()
    if request.method == 'POST':
        try:
            s.legal_name = request.form.get('legal_name', '').strip()
            s.brand_name = request.form.get('brand_name', '').strip()
            s.llpin = request.form.get('llpin', '').strip()
            s.incorporation_date = request.form.get('incorporation_date', '').strip()
            s.registered_address = request.form.get('registered_address', '').strip()
            s.city_for_jurisdiction = request.form.get('city_for_jurisdiction', '').strip()
            s.gstin = request.form.get('gstin', '').strip()
            s.designated_partners = _parse_json_field(request.form.get('designated_partners', '[]'), [])

            s.support_email = request.form.get('support_email', '').strip()
            s.press_email = request.form.get('press_email', '').strip()
            s.careers_email = request.form.get('careers_email', '').strip()
            s.privacy_email = request.form.get('privacy_email', '').strip()
            s.legal_email = request.form.get('legal_email', '').strip()
            s.security_email = request.form.get('security_email', '').strip()
            s.general_email = request.form.get('general_email', '').strip()

            s.grievance_officer_name = request.form.get('grievance_officer_name', '').strip()
            s.grievance_designation = request.form.get('grievance_designation', '').strip()
            s.grievance_email = request.form.get('grievance_email', '').strip()
            s.grievance_phone = request.form.get('grievance_phone', '').strip()
            s.grievance_address = request.form.get('grievance_address', '').strip()
            s.business_hours = request.form.get('business_hours', '').strip()

            s.socials = _parse_json_field(request.form.get('socials', '{}'), {})
            s.home_stats = _parse_json_field(request.form.get('home_stats', '[]'), [])
            s.announcement_banner = _parse_json_field(request.form.get('announcement_banner', '{}'), {})
            s.app_ads_txt = request.form.get('app_ads_txt', '')
            s.cv_retention_months = max(1, int(request.form.get('cv_retention_months') or 12))
            s.contact_anonymize_months = max(1, int(request.form.get('contact_anonymize_months') or 24))
            db.session.commit()
            audit_and_revalidate('update', 'site_settings', 1, tags=['site', 'legal', 'app-ads'])
            flash('Site settings saved and cache revalidated.', 'ok')
        except (ValueError, json.JSONDecodeError) as exc:
            db.session.rollback()
            flash(f'Invalid JSON or numeric value: {exc}', 'error')
        return redirect(url_for('admin.settings'))

    return render_template('admin/settings.html', page='settings', settings=s)


@admin_bp.route('/divisions', methods=['GET'])
@admin_required
def divisions_list():
    items = DivisionDAO.list_all(visible_only=False)
    return render_template('admin/divisions.html', page='divisions', divisions=items)


@admin_bp.route('/divisions/new', methods=['GET', 'POST'])
@admin_bp.route('/divisions/<int:division_id>', methods=['GET', 'POST'])
@admin_required
def division_edit(division_id: int | None = None):
    div = DivisionDAO.get_by_id(division_id) if division_id else Division()
    if division_id and not div:
        abort(404)

    if request.method == 'POST':
        div.name = request.form.get('name', '').strip()
        div.slug = slugify(request.form.get('slug') or div.name)
        div.number_label = request.form.get('number_label', '01').strip()
        div.icon = request.form.get('icon', 'layers').strip()
        div.tagline = request.form.get('tagline', '').strip()
        div.description_md = request.form.get('description_md', '').strip()
        div.sort_order = int(request.form.get('sort_order') or 0)
        div.is_visible = request.form.get('is_visible') == 'on'
        div.seo_title = request.form.get('seo_title', '').strip()
        div.seo_description = request.form.get('seo_description', '').strip()
        db.session.add(div)
        db.session.commit()
        audit_and_revalidate('save', 'division', div.id, tags=['site', 'divisions', f'division:{div.slug}'])
        flash(f'Saved division "{div.name}".', 'ok')
        return redirect(url_for('admin.divisions_list'))

    return render_template('admin/division_form.html', page='divisions', div=div)


@admin_bp.route('/products', methods=['GET'])
@admin_required
def products_list():
    items = ProductDAO.list_filtered(visible_only=False)
    return render_template('admin/products.html', page='products', products=items)


@admin_bp.route('/products/new', methods=['GET', 'POST'])
@admin_bp.route('/products/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def product_edit(product_id: int | None = None):
    prod = ProductDAO.get_by_id(product_id) if product_id else Product()
    if product_id and not prod:
        abort(404)
    divisions = DivisionDAO.list_all(visible_only=False)

    if request.method == 'POST':
        try:
            prod.name = request.form.get('name', '').strip()
            prod.slug = slugify(request.form.get('slug') or prod.name)
            prod.division_id = int(request.form.get('division_id'))
            prod.tagline = request.form.get('tagline', '').strip()
            prod.short_description = request.form.get('short_description', '').strip()
            prod.long_description_md = request.form.get('long_description_md', '').strip()
            prod.status = request.form.get('status', 'coming_soon')
            prod.product_type = request.form.get('product_type', 'web')
            prod.platforms = [p.strip() for p in request.form.get('platforms', '').split(',') if p.strip()]
            prod.website_url = request.form.get('website_url', '').strip()
            prod.play_store_url = request.form.get('play_store_url', '').strip()
            prod.app_store_url = request.form.get('app_store_url', '').strip()
            prod.other_links = _parse_json_field(request.form.get('other_links', '[]'), [])
            prod.features = _parse_json_field(request.form.get('features', '[]'), [])
            prod.tech_tags = [t.strip() for t in request.form.get('tech_tags', '').split(',') if t.strip()]
            prod.faq = _parse_json_field(request.form.get('faq', '[]'), [])
            prod.launch_date = request.form.get('launch_date', '').strip()
            prod.sort_order = int(request.form.get('sort_order') or 0)
            prod.is_featured = request.form.get('is_featured') == 'on'
            prod.is_visible = request.form.get('is_visible') == 'on'

            prod.legal_mode = request.form.get('legal_mode', 'hosted')
            prod.external_privacy_url = request.form.get('external_privacy_url', '').strip()
            prod.external_terms_url = request.form.get('external_terms_url', '').strip()
            prod.external_deletion_url = request.form.get('external_deletion_url', '').strip()

            prod.has_ads = request.form.get('has_ads') == 'on'
            prod.has_iap = request.form.get('has_iap') == 'on'
            prod.has_accounts = request.form.get('has_accounts') == 'on'
            prod.child_directed = request.form.get('child_directed') == 'on'
            prod.uses_att = request.form.get('uses_att') == 'on'
            prod.account_deletion_in_app = request.form.get('account_deletion_in_app', '').strip()
            prod.account_deletion_web = request.form.get('account_deletion_web', '').strip()

            prod.seo_title = request.form.get('seo_title', '').strip()
            prod.seo_description = request.form.get('seo_description', '').strip()

            cross_ids = [int(x) for x in request.form.getlist('cross_division_ids') if int(x) != prod.division_id]
            prod.cross_divisions = [d for d in divisions if d.id in cross_ids]

            logo_file = request.files.get('logo_file')
            if logo_file and logo_file.filename:
                asset = UploadService.save_public_image(logo_file, alt=f'{prod.name} logo', subdir='products')
                prod.logo = asset.path
            elif request.form.get('logo_url') is not None:
                prod.logo = request.form.get('logo_url', '').strip()

            cover_file = request.files.get('cover_file')
            if cover_file and cover_file.filename:
                asset = UploadService.save_public_image(cover_file, alt=f'{prod.name} cover', subdir='products')
                prod.cover = asset.path
            elif request.form.get('cover_url') is not None:
                prod.cover = request.form.get('cover_url', '').strip()

            db.session.add(prod)
            db.session.commit()
            audit_and_revalidate(
                'save', 'product', prod.id, tags=['site', 'divisions', 'products', f'product:{prod.slug}']
            )
            flash(f'Saved product "{prod.name}".', 'ok')
            return redirect(url_for('admin.product_edit', product_id=prod.id))
        except (ValueError, json.JSONDecodeError, UploadValidationError) as exc:
            db.session.rollback()
            flash(f'Error saving product: {exc}', 'error')

    return render_template('admin/product_form.html', page='products', prod=prod, divisions=divisions)


@admin_bp.route('/products/<int:product_id>/media', methods=['GET', 'POST'])
@admin_required
def product_media(product_id: int):
    prod = ProductDAO.get_by_id(product_id) or abort(404)
    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            alt = request.form.get('alt', '').strip()
            if not alt:
                flash('Alt text is required for accessibility.', 'error')
                return redirect(url_for('admin.product_media', product_id=prod.id))
            media_type = request.form.get('type', 'screenshot')
            device_frame = request.form.get('device_frame', 'browser')
            url_val = request.form.get('url', '').strip()
            file_obj = request.files.get('image_file')
            try:
                if file_obj and file_obj.filename:
                    asset = UploadService.save_public_image(file_obj, alt=alt, subdir=f'products/{prod.slug}')
                    url_val = asset.path
                if not url_val:
                    raise UploadValidationError('Provide an uploaded image or URL.')
                next_order = (max((m.sort_order for m in prod.media), default=0)) + 1
                db.session.add(
                    ProductMedia(
                        product_id=prod.id,
                        type=media_type,
                        url=url_val,
                        alt=alt,
                        device_frame=device_frame,
                        sort_order=next_order,
                    )
                )
                db.session.commit()
                audit_and_revalidate('add_media', 'product', prod.id, tags=[f'product:{prod.slug}', 'products'])
                flash('Media added.', 'ok')
            except UploadValidationError as exc:
                flash(str(exc), 'error')
        elif action == 'reorder':
            order_ids = [int(x) for x in request.form.get('order_ids', '').split(',') if x.strip().isdigit()]
            for idx, mid in enumerate(order_ids, start=1):
                item = db.session.get(ProductMedia, mid)
                if item and item.product_id == prod.id:
                    item.sort_order = idx
            db.session.commit()
            audit_and_revalidate('reorder_media', 'product', prod.id, tags=[f'product:{prod.slug}'])
            flash('Media order updated.', 'ok')
        elif action == 'delete':
            mid = int(request.form.get('media_id') or 0)
            item = db.session.get(ProductMedia, mid)
            if item and item.product_id == prod.id:
                db.session.delete(item)
                db.session.commit()
                audit_and_revalidate('delete_media', 'product', prod.id, tags=[f'product:{prod.slug}'])
                flash('Media removed.', 'ok')
        return redirect(url_for('admin.product_media', product_id=prod.id))

    return render_template('admin/product_media.html', page='products', prod=prod)


@admin_bp.route('/products/<int:product_id>/inventory', methods=['GET', 'POST'])
@admin_required
def product_inventory(product_id: int):
    prod = ProductDAO.get_by_id(product_id) or abort(404)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add_data':
            purposes = [p.strip() for p in request.form.get('purpose', '').split(',') if p.strip()]
            db.session.add(
                ProductDataInventory(
                    product_id=prod.id,
                    data_category=request.form.get('data_category', '').strip(),
                    data_type=request.form.get('data_type', '').strip(),
                    collected=request.form.get('collected') == 'on',
                    shared=request.form.get('shared') == 'on',
                    optional=request.form.get('optional') == 'on',
                    ephemeral=request.form.get('ephemeral') == 'on',
                    purpose=purposes,
                    retention=request.form.get('retention', '').strip(),
                    notes=request.form.get('notes', '').strip(),
                )
            )
            db.session.commit()
            audit_and_revalidate('add_data_inventory', 'product', prod.id)
            flash('Data inventory item added.', 'ok')
        elif action == 'del_data':
            row = db.session.get(ProductDataInventory, int(request.form.get('item_id') or 0))
            if row and row.product_id == prod.id:
                db.session.delete(row)
                db.session.commit()
                flash('Data inventory item removed.', 'ok')
        elif action == 'add_sdk':
            db.session.add(
                ProductSdk(
                    product_id=prod.id,
                    name=request.form.get('name', '').strip(),
                    purpose=request.form.get('purpose', '').strip(),
                    privacy_url=request.form.get('privacy_url', '').strip(),
                )
            )
            db.session.commit()
            audit_and_revalidate('add_sdk', 'product', prod.id)
            flash('SDK entry added.', 'ok')
        elif action == 'del_sdk':
            row = db.session.get(ProductSdk, int(request.form.get('sdk_id') or 0))
            if row and row.product_id == prod.id:
                db.session.delete(row)
                db.session.commit()
                flash('SDK entry removed.', 'ok')
        elif action == 'generate_drafts':
            for doc_type in ('privacy', 'terms', 'data-deletion'):
                doc = LegalDAO.get_product_doc(prod.id, doc_type)
                if doc:
                    ver_num = f'draft-{len(doc.versions) + 1}'
                    db.session.add(
                        LegalVersion(
                            document_id=doc.id,
                            version=ver_num,
                            content_md=LegalService.build_app_legal_markdown(prod, doc_type),
                            change_summary=f'Regenerated from {prod.name} data inventory.',
                            status='draft',
                        )
                    )
            db.session.commit()
            audit_and_revalidate('regenerate_legal_drafts', 'product', prod.id)
            flash(f'Generated fresh per-app legal drafts for {prod.name}.', 'ok')
        return redirect(url_for('admin.product_inventory', product_id=prod.id))

    return render_template('admin/product_inventory.html', page='products', prod=prod)


@admin_bp.route('/legal', methods=['GET'])
@admin_required
def legal_list():
    docs = LegalDAO.list_all_documents()
    settings = SiteSettingDAO.get_singleton()
    rows = []
    for doc in docs:
        pub = LegalDAO.current_published_version(doc)
        latest = LegalDAO.latest_version(doc)
        ver = pub or latest
        missing = []
        if ver:
            _, missing = LegalService.resolve_placeholders(
                ver.content_md,
                settings=settings,
                product=doc.product if doc.scope == 'product' else None,
                version=ver,
            )
        rows.append({'doc': doc, 'published': pub, 'latest': latest, 'missing': missing})
    return render_template('admin/legal_list.html', page='legal', rows=rows)


@admin_bp.route('/legal/<int:doc_id>', methods=['GET', 'POST'])
@admin_required
def legal_edit(doc_id: int):
    doc = LegalDAO.get_by_id(doc_id) or abort(404)
    settings = SiteSettingDAO.get_singleton()
    product = doc.product if doc.scope == 'product' else None

    if request.method == 'POST':
        action = request.form.get('action', 'save_draft')
        version_str = request.form.get('version', '').strip()
        effective_date = request.form.get('effective_date', '').strip()
        change_summary = request.form.get('change_summary', '').strip()
        content_md = request.form.get('content_md', '')

        if action == 'save_draft':
            ver_id = request.form.get('version_id')
            target = db.session.get(LegalVersion, int(ver_id)) if ver_id and ver_id.isdigit() else None
            if target and target.document_id == doc.id and target.status == 'draft':
                target.version = version_str or target.version
                target.effective_date = effective_date or None
                target.change_summary = change_summary
                target.content_md = content_md
            else:
                new_ver_label = version_str or f'v{len(doc.versions) + 1}.0'
                target = LegalVersion(
                    document_id=doc.id,
                    version=new_ver_label,
                    effective_date=effective_date or None,
                    change_summary=change_summary,
                    content_md=content_md,
                    status='draft',
                )
                db.session.add(target)
            db.session.commit()
            audit_and_revalidate('save_draft', 'legal_document', doc.id)
            flash('Draft saved (published versions remain immutable).', 'ok')
            return redirect(url_for('admin.legal_edit', doc_id=doc.id))

    selected_id = request.args.get('version_id')
    current_ver = (
        db.session.get(LegalVersion, int(selected_id))
        if selected_id and selected_id.isdigit()
        else (LegalDAO.latest_version(doc))
    )
    resolved_md, missing = ('', [])
    preview_html = ''
    diff_rows = []
    if current_ver:
        resolved_md, missing = LegalService.resolve_placeholders(
            current_ver.content_md, settings=settings, product=product, version=current_ver
        )
        preview_html = _render_md_preview(resolved_md)
        pub = LegalDAO.current_published_version(doc)
        if pub and pub.id != current_ver.id:
            pub_resolved, _ = LegalService.resolve_placeholders(
                pub.content_md, settings=settings, product=product, version=pub
            )
            diff_rows = LegalService.compute_diff(pub_resolved, resolved_md, pub.version, current_ver.version)

    return render_template(
        'admin/legal_edit.html',
        page='legal',
        doc=doc,
        current_ver=current_ver,
        preview_html=preview_html,
        missing=missing,
        diff_rows=diff_rows,
    )


@admin_bp.route('/legal/<int:doc_id>/publish/<int:version_id>', methods=['POST'])
@admin_required
def legal_publish(doc_id: int, version_id: int):
    from flask_login import current_user

    doc = LegalDAO.get_by_id(doc_id) or abort(404)
    ver = db.session.get(LegalVersion, version_id) or abort(404)
    if ver.document_id != doc.id:
        abort(404)

    eff = request.form.get('effective_date', '').strip() or (ver.effective_date or utcnow().strftime('%Y-%m-%d'))
    try:
        LegalService.publish_version(doc, ver, effective_date=eff, admin_user_id=current_user.id)
        tags = ['legal', f'legal:{doc.slug}']
        if doc.product:
            tags.append(f'product:{doc.product.slug}')
        audit_and_revalidate(
            'publish',
            'legal_version',
            ver.id,
            {'version': ver.version, 'effective_date': eff},
            tags=tags,
        )
        flash(f'Published "{doc.title}" v{ver.version} (effective {eff}).', 'ok')
    except UnresolvedPlaceholderError as exc:
        flash(f'Cannot publish — missing required fields in Settings/Product: {", ".join(exc.unresolved)}', 'error')
    return redirect(url_for('admin.legal_edit', doc_id=doc.id, version_id=ver.id))


@admin_bp.route('/blog', methods=['GET'])
@admin_required
def blog_list():
    posts = BlogDAO.list_all_admin()
    return render_template('admin/blog_list.html', page='blog', posts=posts)


@admin_bp.route('/blog/new', methods=['GET', 'POST'])
@admin_bp.route('/blog/<int:post_id>', methods=['GET', 'POST'])
@admin_required
def blog_edit(post_id: int | None = None):
    post = BlogDAO.get_by_id(post_id) if post_id else BlogPost()
    if post_id and not post:
        abort(404)
    authors = TeamDAO.list_all()
    divisions = DivisionDAO.list_all(visible_only=False)

    if request.method == 'POST':
        try:
            post.title = request.form.get('title', '').strip()
            post.slug = slugify(request.form.get('slug') or post.title)
            post.excerpt = request.form.get('excerpt', '').strip()
            post.body_md = request.form.get('body_md', '')
            post.status = request.form.get('status', 'draft')
            post.is_featured = request.form.get('is_featured') == 'on'
            post.author_id = int(request.form['author_id']) if request.form.get('author_id') else None
            post.division_id = int(request.form['division_id']) if request.form.get('division_id') else None
            post.reading_minutes = estimate_reading_minutes(post.body_md)
            post.seo_title = request.form.get('seo_title', '').strip()
            post.seo_description = request.form.get('seo_description', '').strip()
            post.canonical_url = request.form.get('canonical_url', '').strip()

            pub_raw = request.form.get('published_at', '').strip()
            if pub_raw:
                post.published_at = datetime.fromisoformat(pub_raw)
            elif post.status == 'published' and not post.published_at:
                post.published_at = utcnow()

            cover_file = request.files.get('cover_file')
            if cover_file and cover_file.filename:
                asset = UploadService.save_public_image(cover_file, alt=post.title, subdir='blog')
                post.cover = asset.path
            elif request.form.get('cover_url') is not None:
                post.cover = request.form.get('cover_url', '').strip()

            tag_names = [t.strip() for t in request.form.get('tags', '').split(',') if t.strip()]
            tag_objs = []
            for name in tag_names:
                tslug = slugify(name)
                if not tslug:
                    continue
                tag = BlogTag.query.filter_by(slug=tslug).first()
                if not tag:
                    tag = BlogTag(slug=tslug, name=name)
                    db.session.add(tag)
                tag_objs.append(tag)
            post.tags = tag_objs

            db.session.add(post)
            db.session.commit()
            audit_and_revalidate('save', 'blog_post', post.id, tags=['blog', f'blog:{post.slug}', 'site'])
            flash(f'Saved article "{post.title}".', 'ok')
            return redirect(url_for('admin.blog_edit', post_id=post.id))
        except (ValueError, UploadValidationError) as exc:
            db.session.rollback()
            flash(f'Error saving article: {exc}', 'error')

    preview_html = _render_md_preview(post.body_md or '') if post.id else ''
    return render_template(
        'admin/blog_form.html',
        page='blog',
        post=post,
        authors=authors,
        divisions=divisions,
        preview_html=preview_html,
    )


@admin_bp.route('/team', methods=['GET', 'POST'])
@admin_required
def team_list():
    members = TeamDAO.list_all()
    return render_template('admin/team.html', page='team', members=members)


@admin_bp.route('/team/new', methods=['GET', 'POST'])
@admin_bp.route('/team/<int:member_id>', methods=['GET', 'POST'])
@admin_required
def team_edit(member_id: int | None = None):
    member = TeamDAO.get_by_id(member_id) if member_id else TeamMember()
    if member_id and not member:
        abort(404)

    if request.method == 'POST':
        try:
            member.name = request.form.get('name', '').strip()
            member.slug = slugify(request.form.get('slug') or member.name)
            member.role = request.form.get('role', '').strip()
            member.bio = request.form.get('bio', '').strip()
            member.links = _parse_json_field(request.form.get('links', '{}'), {})
            member.sort_order = int(request.form.get('sort_order') or 0)
            member.show_on_site = request.form.get('show_on_site') == 'on'
            member.is_author = request.form.get('is_author') == 'on'

            photo_file = request.files.get('photo_file')
            if photo_file and photo_file.filename:
                asset = UploadService.save_public_image(photo_file, alt=member.name, subdir='team')
                member.photo = asset.path
            elif request.form.get('photo_url') is not None:
                member.photo = request.form.get('photo_url', '').strip()

            db.session.add(member)
            db.session.commit()
            audit_and_revalidate('save', 'team_member', member.id, tags=['team', 'site'])
            flash(f'Saved team member "{member.name}".', 'ok')
            return redirect(url_for('admin.team_list'))
        except (ValueError, json.JSONDecodeError, UploadValidationError) as exc:
            db.session.rollback()
            flash(f'Error saving team member: {exc}', 'error')

    return render_template('admin/team_form.html', page='team', member=member)


@admin_bp.route('/redirects', methods=['GET', 'POST'])
@admin_required
def redirects_list():
    from models.media import Redirect

    if request.method == 'POST':
        action = request.form.get('action', 'add')
        if action == 'add':
            src = '/' + request.form.get('from_path', '').strip().lstrip('/')
            dst = request.form.get('to_path', '').strip()
            code = int(request.form.get('code') or 301)
            if src != '/' and dst:
                existing = Redirect.query.filter_by(from_path=src).first()
                if existing:
                    existing.to_path = dst
                    existing.code = code
                    existing.is_active = True
                else:
                    db.session.add(Redirect(from_path=src, to_path=dst, code=code, is_active=True))
                db.session.commit()
                audit_and_revalidate('save', 'redirect', src, tags=['redirects'])
                flash('Redirect saved.', 'ok')
        elif action == 'delete':
            r = db.session.get(Redirect, int(request.form.get('redirect_id') or 0))
            if r:
                db.session.delete(r)
                db.session.commit()
                audit_and_revalidate('delete', 'redirect', r.id, tags=['redirects'])
                flash('Redirect deleted.', 'ok')
        return redirect(url_for('admin.redirects_list'))

    return render_template('admin/redirects.html', page='redirects', items=MediaRedirectDAO.list_all_redirects())


@admin_bp.route('/media', methods=['GET', 'POST'])
@admin_required
def media_library():
    from flask_login import current_user

    if request.method == 'POST':
        alt = request.form.get('alt', '').strip()
        if not alt:
            flash('Alt text is required for uploaded media.', 'error')
            return redirect(url_for('admin.media_library'))
        try:
            asset = UploadService.save_public_image(
                request.files.get('image_file'),
                alt=alt,
                uploaded_by_id=current_user.id,
                subdir='library',
            )
            audit_and_revalidate('upload', 'media_asset', asset.id)
            flash(f'Uploaded {asset.path} ({asset.width}x{asset.height}).', 'ok')
        except UploadValidationError as exc:
            flash(str(exc), 'error')
        return redirect(url_for('admin.media_library'))

    return render_template('admin/media.html', page='media', assets=MediaRedirectDAO.list_media())
