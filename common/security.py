import io
import os
import secrets
from functools import wraps

import pyotp
import qrcode
import qrcode.image.svg
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from flask import current_app, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

_ph = PasswordHasher()


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    if not password_hash or not password:
        return False
    try:
        return _ph.verify(password_hash, password)
    except (VerifyMismatchError, Exception):
        return False


def generate_totp_secret() -> str:
    return pyotp.random_base32()


def verify_totp(secret: str, code: str) -> bool:
    if not secret or not code:
        return False
    cleaned = ''.join(ch for ch in code.strip() if ch.isdigit())
    if len(cleaned) != 6:
        return False
    return pyotp.TOTP(secret).verify(cleaned, valid_window=1)


def totp_provisioning_uri(secret: str, email: str, issuer: str = 'Ramanouse Labs Admin') -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name=issuer)


def totp_qr_svg_data_uri(uri: str) -> str:
    img = qrcode.make(uri, image_factory=qrcode.image.svg.SvgPathImage)
    buf = io.BytesIO()
    img.save(buf)
    svg_bytes = buf.getvalue()
    import base64

    b64 = base64.b64encode(svg_bytes).decode('ascii')
    return f'data:image/svg+xml;base64,{b64}'


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config['ADMIN_SIGNING_KEY'], salt='ramanouse-cv-download')


def sign_cv_token(application_id: int) -> str:
    return _serializer().dumps({'application_id': application_id, 'nonce': secrets.token_hex(6)})


def verify_cv_token(token: str, max_age_seconds: int = 300) -> int | None:
    try:
        data = _serializer().loads(token, max_age=max_age_seconds)
        return int(data['application_id'])
    except (BadSignature, SignatureExpired, KeyError, TypeError, ValueError):
        return None


# Magic-byte validation for CV uploads (PDF, DOC, DOCX) and images (PNG, JPEG, WebP)
CV_ALLOWED_MIMES = {
    'application/pdf': '.pdf',
    'application/msword': '.doc',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
}

IMAGE_ALLOWED_EXTS = {'.png', '.jpg', '.jpeg', '.webp'}


def detect_cv_type(header_bytes: bytes, filename: str) -> tuple[str, str] | None:
    ext = os.path.splitext((filename or '').lower())[1]
    if header_bytes.startswith(b'%PDF-') and ext == '.pdf':
        return ('application/pdf', '.pdf')
    # Legacy OLE Compound Document (.doc)
    if header_bytes.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1') and ext == '.doc':
        return ('application/msword', '.doc')
    # OOXML ZIP archive (.docx)
    if header_bytes.startswith(b'PK\x03\x04') and ext == '.docx':
        return ('application/vnd.openxmlformats-officedocument.wordprocessingml.document', '.docx')
    return None


def detect_image_magic(header_bytes: bytes) -> bool:
    if header_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        return True
    if header_bytes.startswith(b'\xff\xd8\xff'):
        return True
    if len(header_bytes) >= 12 and header_bytes[:4] == b'RIFF' and header_bytes[8:12] == b'WEBP':
        return True
    return False


def rate_limit_key() -> str:
    from common.utils import client_ip

    return client_ip()


def admin_csrf_exempt_api(bp_or_fn):
    return bp_or_fn


def is_valid_admin_ip() -> bool:
    import ipaddress
    from common.utils import client_ip

    cidrs = current_app.config.get('ADMIN_ALLOW_NETWORKS') or []
    if not cidrs:
        return True
    try:
        addr = ipaddress.ip_address(client_ip())
    except ValueError:
        return False
    return any(addr in ipaddress.ip_network(cidr, strict=False) for cidr in cidrs)


def json_only(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not request.is_json:
            from common.responses import api_error

            return api_error('invalid_content_type', 'Expected application/json body.', 415)
        return fn(*args, **kwargs)

    return wrapper
