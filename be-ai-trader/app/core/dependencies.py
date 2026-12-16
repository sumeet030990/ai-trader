"""Wires the layers together: route -> controller -> service -> repository -> DB session."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.audit_log_repository import AuditLogRepository
from app.services.audit_service import AuditService

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_audit_service(session: DbSession) -> AuditService:
    return AuditService(AuditLogRepository(session))


AuditServiceDep = Annotated[AuditService, Depends(get_audit_service)]
