from app import db
from common.utils import utcnow
from models.careers import JobApplication
from models.contact import ContactMessage
from models.jobs_queue import EmailJob


class InboxDAO:
    @staticmethod
    def create_contact_message(**kwargs) -> ContactMessage:
        msg = ContactMessage(**kwargs)
        db.session.add(msg)
        db.session.commit()
        return msg

    @staticmethod
    def list_contact_messages(enquiry_type: str | None = None, status: str | None = None) -> list[ContactMessage]:
        q = ContactMessage.query
        if enquiry_type:
            q = q.filter(ContactMessage.enquiry_type == enquiry_type)
        if status:
            q = q.filter(ContactMessage.status == status)
        return q.order_by(ContactMessage.created_at.desc(), ContactMessage.id.desc()).all()

    @staticmethod
    def get_contact_message(msg_id: int) -> ContactMessage | None:
        return db.session.get(ContactMessage, msg_id)

    @staticmethod
    def create_application(**kwargs) -> JobApplication:
        app_row = JobApplication(**kwargs)
        db.session.add(app_row)
        db.session.commit()
        return app_row

    @staticmethod
    def list_applications(status: str | None = None, job_id: int | None = None) -> list[JobApplication]:
        q = JobApplication.query
        if status:
            q = q.filter(JobApplication.status == status)
        if job_id is not None:
            q = q.filter(JobApplication.job_id == job_id)
        return q.order_by(JobApplication.created_at.desc(), JobApplication.id.desc()).all()

    @staticmethod
    def get_application(app_id: int) -> JobApplication | None:
        return db.session.get(JobApplication, app_id)

    @staticmethod
    def enqueue_email(
        to_email: str,
        subject: str,
        html_body: str,
        text_body: str = '',
        to_name: str = '',
        reply_to: str = '',
        tags: list[str] | None = None,
    ) -> EmailJob:
        job = EmailJob(
            to_email=to_email,
            to_name=to_name,
            reply_to=reply_to,
            subject=subject,
            html_body=html_body,
            text_body=text_body,
            tags=tags or [],
            status='pending',
        )
        db.session.add(job)
        db.session.commit()
        return job

    @staticmethod
    def pending_emails(limit: int = 20) -> list[EmailJob]:
        return (
            EmailJob.query.filter(EmailJob.status == 'pending', EmailJob.attempts < 5)
            .order_by(EmailJob.created_at.asc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def mark_email_sent(job: EmailJob):
        job.status = 'sent'
        job.sent_at = utcnow()
        job.attempts += 1
        db.session.commit()

    @staticmethod
    def mark_email_failed(job: EmailJob, error_msg: str):
        job.attempts += 1
        job.last_error = error_msg[:1000]
        if job.attempts >= 5:
            job.status = 'failed'
        db.session.commit()
