from html import escape

from dao.content_dao import SiteSettingDAO
from dao.inbox_dao import InboxDAO
from integrations.mail import MailClient


class MailService:
    @staticmethod
    def recipient_for_enquiry(enquiry_type: str) -> str:
        s = SiteSettingDAO.get_singleton()
        mapping = {
            'support': s.support_email,
            'press': s.press_email,
            'careers': s.careers_email,
            'privacy': s.privacy_email,
            'grievance': s.grievance_email or s.privacy_email,
            'security': s.security_email,
            'partnerships': s.general_email,
            'general': s.general_email,
        }
        chosen = (mapping.get(enquiry_type) or s.general_email or s.support_email or '').strip()
        return chosen

    @classmethod
    def queue_contact_notifications(cls, message_row):
        settings = SiteSettingDAO.get_singleton()
        brand = settings.brand_name or 'Ramanouse Labs'
        inbox_email = cls.recipient_for_enquiry(message_row.enquiry_type)
        product_name = message_row.product.name if message_row.product else 'N/A'

        if inbox_email:
            extra_html = ''
            extra_lines = []
            if message_row.extra:
                for k, v in message_row.extra.items():
                    if v:
                        extra_html += f'<p><strong>{escape(str(k))}:</strong> {escape(str(v))}</p>'
                        extra_lines.append(f'{k}: {v}')
            html = (
                f'<h2>[{escape(message_row.enquiry_type.upper())}] {escape(message_row.subject)}</h2>'
                f'<p><strong>Reference:</strong> {escape(message_row.reference_code)}</p>'
                f'<p><strong>From:</strong> {escape(message_row.name)} &lt;{escape(message_row.email)}&gt;</p>'
                f'<p><strong>Product:</strong> {escape(product_name)}</p>'
                f'{extra_html}'
                f'<hr><p>{escape(message_row.body).replace(chr(10), "<br>")}</p>'
            )
            text = (
                f'[{message_row.enquiry_type.upper()}] {message_row.subject}\n'
                f'Reference: {message_row.reference_code}\n'
                f'From: {message_row.name} <{message_row.email}>\n'
                f'Product: {product_name}\n'
                + ('\n'.join(extra_lines) + '\n' if extra_lines else '')
                + f'\n{message_row.body}\n'
            )
            subj = f'[{brand}] {message_row.enquiry_type.title()}: {message_row.subject} ({message_row.reference_code})'
            InboxDAO.enqueue_email(
                to_email=inbox_email,
                subject=subj,
                html_body=html,
                text_body=text,
                reply_to=message_row.email,
                tags=['contact-inbox', message_row.enquiry_type],
            )

        # Acknowledgement to sender (critical for IT Rules 2021 24h grievance acknowledgement)
        ack_html = (
            f'<p>Hi {escape(message_row.name)},</p>'
            f'<p>Thank you for contacting {escape(brand)}. We have received your '
            f'{escape(message_row.enquiry_type)} message.</p>'
            f'<p><strong>Reference number:</strong> {escape(message_row.reference_code)}</p>'
            f'<p><strong>Subject:</strong> {escape(message_row.subject)}</p>'
            '<p>Our team will review it and get back to you as soon as possible.</p>'
            f'<p>— {escape(brand)}</p>'
        )
        ack_text = (
            f'Hi {message_row.name},\n\n'
            f'Thank you for contacting {brand}. We have received your {message_row.enquiry_type} message.\n'
            f'Reference number: {message_row.reference_code}\n'
            f'Subject: {message_row.subject}\n\n'
            f'— {brand}\n'
        )
        InboxDAO.enqueue_email(
            to_email=message_row.email,
            to_name=message_row.name,
            subject=f'We received your message ({message_row.reference_code}) — {brand}',
            html_body=ack_html,
            text_body=ack_text,
            tags=['contact-ack', message_row.enquiry_type],
        )

    @staticmethod
    def queue_application_notifications(application_row, admin_base_url: str):
        settings = SiteSettingDAO.get_singleton()
        brand = settings.brand_name or 'Ramanouse Labs'
        careers_inbox = (settings.careers_email or settings.general_email or '').strip()
        job_title = application_row.job.title if application_row.job else 'Role'
        admin_link = f'{admin_base_url.rstrip("/")}/admin/applications/{application_row.id}'

        if careers_inbox:
            html = (
                f'<h2>New application: {escape(job_title)}</h2>'
                f'<p><strong>Applicant:</strong> {escape(application_row.name)} '
                f'&lt;{escape(application_row.email)}&gt;</p>'
                f'<p><strong>Location:</strong> {escape(application_row.location or "Not stated")}</p>'
                f'<p><a href="{escape(admin_link)}">Review application & download CV in Admin</a></p>'
            )
            text = (
                f'New application for {job_title}\n'
                f'Applicant: {application_row.name} <{application_row.email}>\n'
                f'Review in Admin: {admin_link}\n'
            )
            InboxDAO.enqueue_email(
                to_email=careers_inbox,
                subject=f'[{brand} Careers] New application for {job_title} — {application_row.name}',
                html_body=html,
                text_body=text,
                reply_to=application_row.email,
                tags=['careers-inbox'],
            )

        ack_html = (
            f'<p>Hi {escape(application_row.name)},</p>'
            f'<p>Thank you for applying for <strong>{escape(job_title)}</strong> at {escape(brand)}.</p>'
            '<p>We have received your application and CV. Our team reviews every application carefully '
            'and will reach out if there is a fit.</p>'
            f'<p>— {escape(brand)} Careers</p>'
        )
        ack_text = (
            f'Hi {application_row.name},\n\n'
            f'Thank you for applying for {job_title} at {brand}. We have received your application.\n\n'
            f'— {brand} Careers\n'
        )
        InboxDAO.enqueue_email(
            to_email=application_row.email,
            to_name=application_row.name,
            subject=f'Application received: {job_title} — {brand}',
            html_body=ack_html,
            text_body=ack_text,
            tags=['careers-ack'],
        )

    @staticmethod
    def flush_queue(limit: int = 20) -> dict:
        sent = 0
        failed = 0
        for job in InboxDAO.pending_emails(limit=limit):
            ok, err = MailClient.send(
                to_email=job.to_email,
                subject=job.subject,
                html_body=job.html_body,
                text_body=job.text_body,
                to_name=job.to_name,
                reply_to=job.reply_to,
                tags=job.tags or [],
            )
            if ok:
                InboxDAO.mark_email_sent(job)
                sent += 1
            else:
                InboxDAO.mark_email_failed(job, err)
                failed += 1
        return {'sent': sent, 'failed': failed}
