from marshmallow import EXCLUDE, Schema, ValidationError, fields, pre_load, validate, validates_schema


ENQUIRY_TYPES = (
    'general',
    'support',
    'partnerships',
    'press',
    'careers',
    'privacy',
    'grievance',
    'security',
)

PRIVACY_REQUEST_TYPES = (
    'access',
    'correction',
    'deletion',
    'portability',
    'opt_out',
    'grievance',
    'other',
)


class ProductsQuerySchema(Schema):
    class Meta:
        unknown = EXCLUDE

    division = fields.String(load_default=None, validate=validate.Length(max=80))
    featured = fields.Boolean(load_default=None)
    platform = fields.String(load_default=None, validate=validate.Length(max=40))
    status = fields.String(
        load_default=None,
        validate=validate.OneOf(('live', 'beta', 'coming_soon', 'retired')),
    )


class BlogQuerySchema(Schema):
    class Meta:
        unknown = EXCLUDE

    page = fields.Integer(load_default=1, validate=validate.Range(min=1, max=1000))
    per_page = fields.Integer(load_default=9, validate=validate.Range(min=1, max=50))
    tag = fields.String(load_default=None, validate=validate.Length(max=80))


class ContactBodySchema(Schema):
    class Meta:
        unknown = EXCLUDE

    enquiry_type = fields.String(required=True, validate=validate.OneOf(ENQUIRY_TYPES))
    product_slug = fields.String(load_default='', allow_none=True, validate=validate.Length(max=120))
    name = fields.String(required=True, validate=validate.Length(min=2, max=160))
    email = fields.Email(required=True, validate=validate.Length(max=191))
    subject = fields.String(required=True, validate=validate.Length(min=3, max=240))
    body = fields.String(required=True, validate=validate.Length(min=10, max=8000))
    request_type = fields.String(load_default='', allow_none=True, validate=validate.Length(max=64))
    jurisdiction = fields.String(load_default='', allow_none=True, validate=validate.Length(max=80))
    account_identifier = fields.String(load_default='', allow_none=True, validate=validate.Length(max=191))
    consent = fields.Boolean(required=True)
    turnstile_token = fields.String(load_default='', allow_none=True, validate=validate.Length(max=4096))
    website_hp = fields.String(load_default='', allow_none=True, validate=validate.Length(max=200))

    @pre_load
    def empty_urls_to_none(self, data, **kwargs):
        out = dict(data)
        for key in ('linkedin_url', 'portfolio_url'):
            if isinstance(out.get(key), str) and not out[key].strip():
                out[key] = None
        return out

    @validates_schema
    def validate_fields(self, data, **kwargs):
        if not data.get('consent'):
            raise ValidationError({'consent': ['You must consent so we can process your enquiry.']})
        enquiry = data.get('enquiry_type')
        if enquiry in ('privacy', 'grievance'):
            req_type = (data.get('request_type') or '').strip()
            if req_type not in PRIVACY_REQUEST_TYPES:
                raise ValidationError({'request_type': ['Please select the type of privacy or grievance request.']})


class JobApplyFormSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    name = fields.String(required=True, validate=validate.Length(min=2, max=160))
    email = fields.Email(required=True, validate=validate.Length(max=191))
    phone = fields.String(load_default='', allow_none=True, validate=validate.Length(max=40))
    location = fields.String(load_default='', allow_none=True, validate=validate.Length(max=160))
    linkedin_url = fields.URL(load_default='', allow_none=True, schemes={'http', 'https'})
    portfolio_url = fields.URL(load_default='', allow_none=True, schemes={'http', 'https'})
    cover_note = fields.String(load_default='', allow_none=True, validate=validate.Length(max=5000))
    consent = fields.Boolean(required=True)
    turnstile_token = fields.String(load_default='', allow_none=True, validate=validate.Length(max=4096))
    website_hp = fields.String(load_default='', allow_none=True, validate=validate.Length(max=200))

    @pre_load
    def empty_urls_to_none(self, data, **kwargs):
        out = dict(data)
        for key in ('linkedin_url', 'portfolio_url'):
            if isinstance(out.get(key), str) and not out[key].strip():
                out[key] = None
        return out

    @validates_schema
    def validate_consent(self, data, **kwargs):
        if not data.get('consent'):
            raise ValidationError({'consent': ['You must accept the Applicant Privacy Notice to apply.']})
