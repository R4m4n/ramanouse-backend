import hashlib
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import current_app, request


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def iso_utc(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    else:
        dt = dt.astimezone(timezone.utc)
    return dt.isoformat().replace('+00:00', 'Z')


def slugify(value: str) -> str:
    text = (value or '').strip().lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    return re.sub(r'-{2,}', '-', text).strip('-')


def client_ip() -> str:
    # Prefer Cloudflare / proxy headers when deployed behind reverse proxy.
    for header in ('CF-Connecting-IP', 'X-Forwarded-For', 'X-Real-IP'):
        val = request.headers.get(header)
        if val:
            return val.split(',')[0].strip()
    return request.remote_addr or '127.0.0.1'


def hash_ip(ip: str | None) -> str:
    salt = current_app.config.get('SECRET_KEY', 'salt')
    raw = f'{salt}:{ip or ""}'.encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def is_safe_http_url(url: str | None) -> bool:
    if not url:
        return True
    parsed = urlparse(url.strip())
    return parsed.scheme in ('http', 'https') and bool(parsed.netloc)


def estimate_reading_minutes(markdown_text: str | None) -> int:
    if not markdown_text:
        return 1
    words = len(re.findall(r'\b\w+\b', markdown_text))
    return max(1, round(words / 220))
