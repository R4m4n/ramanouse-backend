class Routes:
    API_PREFIX = '/v1'

    HEALTH = '/healthz'
    UPLOADS_PUBLIC = '/uploads/public/<path:filename>'

    # Public API (/v1)
    API_SITE = API_PREFIX + '/site'
    API_DIVISIONS = API_PREFIX + '/divisions'
    API_DIVISION = API_PREFIX + '/divisions/<slug>'
    API_PRODUCTS = API_PREFIX + '/products'
    API_PRODUCT = API_PREFIX + '/products/<slug>'

    API_LEGAL_HUB = API_PREFIX + '/legal'
    API_LEGAL_DOC = API_PREFIX + '/legal/<slug>'
    API_LEGAL_HISTORY = API_PREFIX + '/legal/<slug>/history'
    API_LEGAL_VERSION = API_PREFIX + '/legal/<slug>/versions/<version>'
    API_LEGAL_APP_DOC = API_PREFIX + '/legal/apps/<product>/<doc>'

    API_BLOG = API_PREFIX + '/blog'
    API_BLOG_POST = API_PREFIX + '/blog/<slug>'
    API_TEAM = API_PREFIX + '/team'
    API_JOBS = API_PREFIX + '/jobs'
    API_JOB = API_PREFIX + '/jobs/<slug>'
    API_JOB_APPLY = API_PREFIX + '/jobs/<slug>/apply'
    API_CONTACT = API_PREFIX + '/contact'
    API_REDIRECTS = API_PREFIX + '/redirects'
    API_APP_ADS = API_PREFIX + '/app-ads.txt'

    # Admin Panel (/admin)
    ADMIN = '/admin'
    ADMIN_LOGIN = '/admin/login'
    ADMIN_2FA = '/admin/2fa'
    ADMIN_2FA_SETUP = '/admin/2fa/setup'
    ADMIN_LOGOUT = '/admin/logout'
    ADMIN_REVALIDATE = '/admin/revalidate'

    ADMIN_SETTINGS = '/admin/settings'
    ADMIN_DIVISIONS = '/admin/divisions'
    ADMIN_DIVISION_NEW = '/admin/divisions/new'
    ADMIN_DIVISION_EDIT = '/admin/divisions/<int:division_id>'

    ADMIN_PRODUCTS = '/admin/products'
    ADMIN_PRODUCT_NEW = '/admin/products/new'
    ADMIN_PRODUCT_EDIT = '/admin/products/<int:product_id>'
    ADMIN_PRODUCT_MEDIA = '/admin/products/<int:product_id>/media'
    ADMIN_PRODUCT_INVENTORY = '/admin/products/<int:product_id>/inventory'

    ADMIN_LEGAL = '/admin/legal'
    ADMIN_LEGAL_EDIT = '/admin/legal/<int:doc_id>'
    ADMIN_LEGAL_PUBLISH = '/admin/legal/<int:doc_id>/publish/<int:version_id>'
    ADMIN_LEGAL_PREVIEW_APP = '/admin/legal/apps/<int:product_id>/preview/<doc_type>'

    ADMIN_BLOG = '/admin/blog'
    ADMIN_BLOG_NEW = '/admin/blog/new'
    ADMIN_BLOG_EDIT = '/admin/blog/<int:post_id>'

    ADMIN_TEAM = '/admin/team'
    ADMIN_TEAM_NEW = '/admin/team/new'
    ADMIN_TEAM_EDIT = '/admin/team/<int:member_id>'

    ADMIN_JOBS = '/admin/jobs'
    ADMIN_JOB_NEW = '/admin/jobs/new'
    ADMIN_JOB_EDIT = '/admin/jobs/<int:job_id>'
    ADMIN_APPLICATIONS = '/admin/applications'
    ADMIN_APPLICATION_DETAIL = '/admin/applications/<int:app_id>'
    ADMIN_APPLICATION_CV = '/admin/applications/cv/<token>'

    ADMIN_MESSAGES = '/admin/messages'
    ADMIN_MESSAGE_DETAIL = '/admin/messages/<int:msg_id>'

    ADMIN_REDIRECTS = '/admin/redirects'
    ADMIN_MEDIA = '/admin/media'
    ADMIN_AUDIT = '/admin/audit'
    ADMIN_RETENTION = '/admin/retention/run'
