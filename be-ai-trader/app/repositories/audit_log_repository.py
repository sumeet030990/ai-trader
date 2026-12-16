from app.models.audit_log import AuditLog
from app.repositories.base_repository import AppendOnlyRepository


class AuditLogRepository(AppendOnlyRepository[AuditLog]):
    model = AuditLog
