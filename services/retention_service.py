import os
from datetime import timedelta

from app import db
from common.utils import utcnow
from dao.content_dao import SiteSettingDAO
from models.careers import JobApplication
from models.contact import ContactMessage
from services.upload_service import UploadService


class RetentionService:
    """Deletes expired CV applications and anonymizes old resolved contact messages."""

    @staticmethod
    def run_cleanup() -> dict:
        settings = SiteSettingDAO.get_singleton()
        now = utcnow()
        cv_months = max(1, int(settings.cv_retention_months or 12))
        msg_months = max(1, int(settings.contact_anonymize_months or 24))

        app_cutoff = now - timedelta(days=30 * cv_months)
        expired_apps = JobApplication.query.filter(JobApplication.created_at < app_cutoff).all()
        deleted_apps = 0
        for app_row in expired_apps:
            disk_path = UploadService.resolve_private_cv_path(app_row.cv_path)
            if disk_path and os.path.isfile(disk_path):
                try:
                    os.remove(disk_path)
                except OSError:
                    pass
            db.session.delete(app_row)
            deleted_apps += 1

        msg_cutoff = now - timedelta(days=30 * msg_months)
        old_msgs = ContactMessage.query.filter(
            ContactMessage.created_at < msg_cutoff,
            ContactMessage.anonymized_at.is_(None),
        ).all()
        anonymized_msgs = 0
        for msg in old_msgs:
            msg.name = '[anonymized]'
            msg.email = 'anonymized@redacted.invalid'
            msg.subject = f'[{msg.enquiry_type}] (anonymized after retention period)'
            msg.body = '[Message body purged per data retention policy.]'
            msg.extra = {}
            msg.ip_hash = ''
            msg.anonymized_at = now
            anonymized_msgs += 1

        db.session.commit()
        return {
            'deleted_applications': deleted_apps,
            'anonymized_messages': anonymized_msgs,
        }
