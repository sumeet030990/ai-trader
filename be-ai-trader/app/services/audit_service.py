import uuid
from typing import Any

from pydantic import TypeAdapter

from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository

_details_adapter = TypeAdapter(dict[str, Any])


class AuditService:
    def __init__(self, repository: AuditLogRepository) -> None:
        self.repository = repository

    async def record(
        self,
        *,
        action: str,
        user_id: uuid.UUID | None = None,
        details: dict[str, Any] | None = None,
    ) -> AuditLog:
        """Add an audit record in the caller's transaction, so both are saved or neither is.

        Name actions like `exchange_account.connected`. Leave `user_id` empty for system jobs.
        Never put passwords, tokens, API keys or whole request bodies in `details`:
        audit rows can't be changed or deleted later.
        """
        return await self.repository.create(
            {
                "action": action,
                "user_id": user_id,
                # Decimal, UUID and datetime values become text; NaN and Infinity become null.
                "details": _details_adapter.dump_python(details or {}, mode="json"),
            }
        )
