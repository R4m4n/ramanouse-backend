from app import app
from controllers.admin_auth import admin_bp
from controllers.admin_content import admin_bp as _c  # noqa: F401
from controllers.admin_inbox import admin_bp as _i  # noqa: F401
from controllers.api_v1 import api_v1_bp
from controllers.health import health_bp

app.register_blueprint(health_bp)
app.register_blueprint(api_v1_bp)
app.register_blueprint(admin_bp)
