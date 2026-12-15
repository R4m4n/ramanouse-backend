from flask import Blueprint, make_response, request
from marshmallow import ValidationError

from app import csrf, limiter
from common.responses import api_error, api_ok
from common.routes import Routes
from common.security import json_only
from common.utils import client_ip
from dao.content_dao import ProductDAO, SiteSettingDAO
from dao.legal_dao import LegalDAO
from schema.validations import BlogQuerySchema, ContactBodySchema, JobApplyFormSchema, ProductsQuerySchema
from services.legal_service import LegalService, UnresolvedPlaceholderError
from services.public_service import PublicService
from services.upload_service import UploadValidationError

api_v1_bp = Blueprint('api_v1', __name__)
csrf.exempt(api_v1_bp)


@api_v1_bp.route(Routes.API_SITE, methods=['GET'])
def get_site():
    return api_ok(PublicService.get_site_payload())


@api_v1_bp.route(Routes.API_DIVISIONS, methods=['GET'])
def list_divisions():
    return api_ok({'items': PublicService.get_divisions_payload()})


@api_v1_bp.route(Routes.API_DIVISION, methods=['GET'])
def get_division(slug: str):
    payload = PublicService.get_division_detail_payload(slug)
    if not payload:
        return api_error('not_found', 'Division not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_PRODUCTS, methods=['GET'])
def list_products():
    try:
        params = ProductsQuerySchema().load(request.args)
    except ValidationError as exc:
        return api_error('validation_error', 'Invalid product filter parameters.', 400, fields=exc.messages)

    items = PublicService.get_products_payload(
        division=params.get('division'),
        featured=params.get('featured'),
        platform=params.get('platform'),
        status=params.get('status'),
    )
    return api_ok({'items': items})


@api_v1_bp.route(Routes.API_PRODUCT, methods=['GET'])
def get_product(slug: str):
    payload = PublicService.get_product_detail_payload(slug)
    if not payload:
        return api_error('not_found', 'Product not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_LEGAL_HUB, methods=['GET'])
def get_legal_hub():
    return api_ok(LegalService.serialize_hub())


@api_v1_bp.route(Routes.API_LEGAL_DOC, methods=['GET'])
def get_legal_doc(slug: str):
    doc = LegalDAO.get_company_by_slug(slug)
    if not doc:
        return api_error('not_found', 'Legal document not found.', 404)
    try:
        payload, err = LegalService.get_public_document_payload(doc)
    except UnresolvedPlaceholderError as exc:
        return api_error(
            'unresolved_legal_placeholder',
            f'Legal document contains unresolved placeholders: {", ".join(exc.unresolved)}',
            500,
        )
    if err or not payload:
        return api_error('not_found', 'Legal document version not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_LEGAL_HISTORY, methods=['GET'])
def get_legal_history(slug: str):
    doc = LegalDAO.get_company_by_slug(slug)
    if not doc:
        return api_error('not_found', 'Legal document not found.', 404)
    try:
        return api_ok(LegalService.get_history_payload(doc))
    except UnresolvedPlaceholderError as exc:
        return api_error(
            'unresolved_legal_placeholder',
            f'Legal version history contains unresolved placeholders: {", ".join(exc.unresolved)}',
            500,
        )


@api_v1_bp.route(Routes.API_LEGAL_VERSION, methods=['GET'])
def get_legal_version(slug: str, version: str):
    doc = LegalDAO.get_company_by_slug(slug)
    if not doc:
        return api_error('not_found', 'Legal document not found.', 404)
    try:
        payload, err = LegalService.get_public_document_payload(doc, version_str=version)
    except UnresolvedPlaceholderError as exc:
        return api_error(
            'unresolved_legal_placeholder',
            f'Legal document version contains unresolved placeholders: {", ".join(exc.unresolved)}',
            500,
        )
    if err or not payload:
        return api_error('not_found', 'Requested legal version was not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_LEGAL_APP_DOC, methods=['GET'])
def get_app_legal_doc(product: str, doc: str):
    if doc not in ('privacy', 'terms', 'data-deletion'):
        return api_error('not_found', 'Legal document type not found.', 404)

    prod = ProductDAO.get_by_slug(product, visible_only=True)
    if not prod:
        return api_error('not_found', 'Product not found.', 404)

    if prod.legal_mode == 'external':
        ext_map = {
            'privacy': prod.external_privacy_url,
            'terms': prod.external_terms_url,
            'data-deletion': prod.external_deletion_url,
        }
        target = (ext_map.get(doc) or prod.external_privacy_url or prod.website_url or '').strip()
        if not target:
            return api_error('not_found', 'External legal policy URL is not configured.', 404)
        return api_ok({
            'redirect': target,
            'code': 301,
            'product': {'slug': prod.slug, 'name': prod.name},
            'doc_type': doc,
        })

    legal_doc = LegalDAO.get_product_doc(prod.id, doc)
    if not legal_doc:
        return api_error('not_found', 'Product legal document not found.', 404)
    try:
        payload, err = LegalService.get_public_document_payload(legal_doc)
    except UnresolvedPlaceholderError as exc:
        return api_error(
            'unresolved_legal_placeholder',
            f'Product legal document contains unresolved placeholders: {", ".join(exc.unresolved)}',
            500,
        )
    if err or not payload:
        return api_error('not_found', 'Product legal document not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_BLOG, methods=['GET'])
def list_blog():
    try:
        params = BlogQuerySchema().load(request.args)
    except ValidationError as exc:
        return api_error('validation_error', 'Invalid blog query parameters.', 400, fields=exc.messages)
    return api_ok(
        PublicService.get_blog_list_payload(
            page=params['page'],
            per_page=params['per_page'],
            tag_slug=params.get('tag'),
        )
    )


@api_v1_bp.route(Routes.API_BLOG_POST, methods=['GET'])
def get_blog_post(slug: str):
    payload = PublicService.get_blog_post_payload(slug)
    if not payload:
        return api_error('not_found', 'Blog post not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_TEAM, methods=['GET'])
def list_team():
    return api_ok({'items': PublicService.get_team_payload()})


@api_v1_bp.route(Routes.API_JOBS, methods=['GET'])
def list_jobs():
    return api_ok({'items': PublicService.get_open_jobs_payload()})


@api_v1_bp.route(Routes.API_JOB, methods=['GET'])
def get_job(slug: str):
    payload, err = PublicService.get_job_detail_payload(slug)
    if err == 'closed':
        return api_error('job_closed', 'This position is closed.', 410)
    if err or not payload:
        return api_error('not_found', 'Job posting not found.', 404)
    return api_ok(payload)


@api_v1_bp.route(Routes.API_REDIRECTS, methods=['GET'])
def list_redirects():
    return api_ok({'items': PublicService.get_redirects_payload()})


@api_v1_bp.route(Routes.API_APP_ADS, methods=['GET'])
def get_app_ads_txt():
    settings = SiteSettingDAO.get_singleton()
    body = settings.app_ads_txt or '# Ramanouse Labs LLP app-ads.txt\n'
    resp = make_response(body, 200)
    resp.headers['Content-Type'] = 'text/plain; charset=utf-8'
    return resp


@api_v1_bp.route(Routes.API_CONTACT, methods=['POST'])
@limiter.limit('5 per hour')
@json_only
def submit_contact():
    raw = request.get_json(silent=True)
    if not isinstance(raw, dict):
        return api_error('bad_request', 'Invalid JSON body.', 400)
    try:
        data = ContactBodySchema().load(raw)
    except ValidationError as exc:
        return api_error('validation_error', 'Please check the highlighted fields.', 422, fields=exc.messages)

    result, err = PublicService.submit_contact(data, client_ip_addr=client_ip())
    if err:
        code, msg, status = err
        return api_error(code, msg, status)
    return api_ok(result, status=201)


@api_v1_bp.route(Routes.API_JOB_APPLY, methods=['POST'])
@limiter.limit('3 per hour')
def submit_job_application(slug: str):
    form_raw = {
        'name': request.form.get('name', ''),
        'email': request.form.get('email', ''),
        'phone': request.form.get('phone', ''),
        'location': request.form.get('location', ''),
        'linkedin_url': request.form.get('linkedin_url', ''),
        'portfolio_url': request.form.get('portfolio_url', ''),
        'cover_note': request.form.get('cover_note', ''),
        'consent': request.form.get('consent', '').lower() in ('1', 'true', 'yes', 'on'),
        'turnstile_token': request.form.get('turnstile_token', '') or request.form.get('cf-turnstile-response', ''),
        'website_hp': request.form.get('website_hp', ''),
    }
    try:
        validated = JobApplyFormSchema().load(form_raw)
    except ValidationError as exc:
        return api_error('validation_error', 'Please check your application details.', 422, fields=exc.messages)

    cv_file = request.files.get('cv')
    try:
        result, err = PublicService.submit_job_application(
            job_slug=slug,
            form_data=validated,
            cv_file=cv_file,
            client_ip_addr=client_ip(),
            user_agent=request.headers.get('User-Agent', ''),
        )
    except UploadValidationError as exc:
        return api_error('invalid_upload', str(exc), 422, fields={'cv': [str(exc)]})

    if err:
        code, msg, status = err
        return api_error(code, msg, status)
    return api_ok(result, status=201)
