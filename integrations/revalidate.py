import logging

import requests
from flask import current_app

log = logging.getLogger(__name__)


class RevalidateClient:
    """Triggers Next.js on-demand tag revalidation after admin publish/update."""

    @staticmethod
    def revalidate(tags: list[str]) -> tuple[bool, str]:
        cfg = current_app.config
        frontend_url = (cfg.get('FRONTEND_URL') or '').rstrip('/')
        secret = cfg.get('REVALIDATE_SECRET') or ''
        clean_tags = sorted({tag.strip() for tag in tags if tag and tag.strip()})

        if not clean_tags:
            return True, 'no-tags'
        if not frontend_url or not secret:
            log.info('Revalidation skipped (FRONTEND_URL or REVALIDATE_SECRET not set): %s', clean_tags)
            return False, 'Revalidation not configured'

        url = f'{frontend_url}/api/revalidate'
        try:
            resp = requests.post(
                url,
                json={'tags': clean_tags},
                headers={'x-revalidate-secret': secret, 'Content-Type': 'application/json'},
                timeout=cfg.get('REVALIDATE_TIMEOUT', 5),
            )
            if resp.status_code >= 400:
                log.warning('Revalidation returned %s: %s', resp.status_code, resp.text[:200])
                return False, f'HTTP {resp.status_code}'
            return True, 'ok'
        except requests.RequestException as exc:
            log.warning('Revalidation failed for %s: %s', url, exc)
            return False, str(exc)
