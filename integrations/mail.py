import logging
import smtplib
from email.message import EmailMessage

import requests
from flask import current_app

log = logging.getLogger(__name__)
BREVO_URL = 'https://api.brevo.com/v3/smtp/email'


class MailClient:
    """Sends transactional email via Brevo REST API (preferred) or SMTP fallback."""

    @staticmethod
    def is_configured() -> bool:
        cfg = current_app.config
        return bool(cfg.get('BREVO_API_KEY') or cfg.get('SMTP_HOST'))

    @classmethod
    def send(
        cls,
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str = '',
        to_name: str = '',
        reply_to: str = '',
        tags: list[str] | None = None,
    ) -> tuple[bool, str]:
        cfg = current_app.config
        if cfg.get('TESTING'):
            return True, 'skipped-in-testing'

        if cfg.get('BREVO_API_KEY'):
            return cls._send_brevo(
                to_email=to_email,
                subject=subject,
                html_body=html_body,
                text_body=text_body,
                to_name=to_name,
                reply_to=reply_to,
                tags=tags,
            )

        if cfg.get('SMTP_HOST'):
            return cls._send_smtp(
                to_email=to_email,
                subject=subject,
                html_body=html_body,
                text_body=text_body,
                to_name=to_name,
                reply_to=reply_to,
            )

        return False, 'No email provider configured (BREVO_API_KEY or SMTP_HOST)'

    @staticmethod
    def _send_brevo(
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str,
        to_name: str,
        reply_to: str,
        tags: list[str] | None,
    ) -> tuple[bool, str]:
        cfg = current_app.config
        payload: dict = {
            'sender': {
                'email': cfg['BREVO_SENDER_EMAIL'],
                'name': cfg['BREVO_SENDER_NAME'],
            },
            'to': [{'email': to_email, **({'name': to_name} if to_name else {})}],
            'subject': subject,
            'htmlContent': html_body,
        }
        if text_body:
            payload['textContent'] = text_body
        if reply_to:
            payload['replyTo'] = {'email': reply_to}
        if tags:
            payload['tags'] = list(tags)

        try:
            resp = requests.post(
                BREVO_URL,
                json=payload,
                timeout=cfg['BREVO_TIMEOUT'],
                headers={
                    'api-key': cfg['BREVO_API_KEY'],
                    'accept': 'application/json',
                    'content-type': 'application/json',
                },
            )
        except requests.RequestException as exc:
            return False, f'Brevo request failed: {exc}'

        if resp.status_code not in (200, 201, 202):
            return False, f'Brevo status {resp.status_code}: {resp.text[:250]}'
        return True, ''

    @staticmethod
    def _send_smtp(
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str,
        to_name: str,
        reply_to: str,
    ) -> tuple[bool, str]:
        cfg = current_app.config
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = f"{cfg['BREVO_SENDER_NAME']} <{cfg['SMTP_FROM']}>"
        msg['To'] = f'{to_name} <{to_email}>' if to_name else to_email
        if reply_to:
            msg['Reply-To'] = reply_to
        msg.set_content(text_body or 'Please view this email in an HTML-capable client.')
        msg.add_alternative(html_body, subtype='html')

        try:
            with smtplib.SMTP(cfg['SMTP_HOST'], cfg['SMTP_PORT'], timeout=15) as server:
                if cfg.get('SMTP_USE_TLS'):
                    server.starttls()
                if cfg.get('SMTP_USER'):
                    server.login(cfg['SMTP_USER'], cfg.get('SMTP_PASSWORD', ''))
                server.send_message(msg)
            return True, ''
        except Exception as exc:
            return False, f'SMTP send failed: {exc}'
