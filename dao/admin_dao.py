from app import db
from models.admin import AdminUser, AuditLog


class AdminDAO:
    @staticmethod
    def get_by_email(email: str) -> AdminUser | None:
        return AdminUser.query.filter_by(email=(email or '').strip().lower()).first()

    @staticmethod
    def get_by_id(user_id: int) -> AdminUser | None:
        return db.session.get(AdminUser, user_id)

    @staticmethod
    def log_action(
        admin_user_id: int | None,
        action: str,
        entity: str,
        entity_id: str | int = '',
        diff: dict | None = None,
        ip_address: str = '',
    ) -> AuditLog:
        entry = AuditLog(
            admin_user_id=admin_user_id,
            action=action,
            entity=entity,
            entity_id=str(entity_id),
            diff=diff or {},
            ip_address=ip_address,
        )
        db.session.add(entry)
        db.session.commit()
        return entry

    @staticmethod
    def list_audit_logs(limit: int = 100) -> list[AuditLog]:
        return AuditLog.query.order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).all()
