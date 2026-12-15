import logging

import requests
from flask import current_app

log = logging.getLogger(__name__)
TURNSTILE_VERIFY_URL = 'https://challenges.cloudflare.com/turnstile/v0/siteverify'


class TurnstileClient:
    """Server-side Cloudflare Turnstile verification."""

    @staticmethod
    def verify(token: str | None, remote_ip: str | None = None) -> tuple[bool, str]:
        cfg = current_app.config
        if cfg.get('TURNSTILE_BYPASS') and not cfg.get('TURNSTILE_SECRET_KEY'):
            return True, ''
        secret = cfg.get('TURNSTILE_SECRET_KEY') or ''
        if not secret:
            if cfg.get('APP_ENV') == 'production':
                return False, 'Captcha verification is not configured.'
            return True, ''

        if not token:
            return False, 'Please complete the security check.'

        payload = {'secret': secret, 'response': token}
        if remote_ip:
            payload['remoteip'] = remote_ip

        try:
            resp = requests.post(TURNSTILE_VERIFY_URL, data=payload, timeout=cfg.get('TURNSTILE_TIMEOUT', 5))
            data = resp.json()
        except Exception as exc:
            log.warning('Turnstile verification error: %s', exc)
            return False, 'Unable to verify security check right now.'

        if not data.get('success'):
            return False, 'Security check failed. Please retry.'
        return True, ''
