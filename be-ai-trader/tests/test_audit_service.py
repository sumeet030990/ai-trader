import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import func, select

from app.core.dependencies import get_audit_service
from app.models.audit_log import AuditLog
from app.repositories.user_repository import UserRepository


async def test_record_saves_who_what_and_when(db_session):
    user = await UserRepository(db_session).create(
        {"email": "audit-user@example.com", "password_hash": "not-a-real-hash"}
    )
    user_id, order_id = user.id, uuid.uuid4()
    saved = await get_audit_service(db_session).record(
        action="order.approved",
        user_id=user_id,
        details={
            "order_id": order_id,
            "price": Decimal("0.10"),
            "at": datetime(2026, 1, 1, tzinfo=UTC),
        },
    )
    await db_session.refresh(saved)  # read the row back from the database
    assert saved.user_id == user_id
    assert saved.action == "order.approved"
    assert saved.details == {
        "order_id": str(order_id),
        "price": "0.10",
        "at": "2026-01-01T00:00:00Z",
    }
    assert saved.created_at.utcoffset() == timedelta(0)


async def test_record_works_without_user_or_details(db_session):
    audit_log = await get_audit_service(db_session).record(action="system.started")
    assert audit_log.user_id is None
    assert audit_log.details == {}


async def test_record_is_undone_when_the_callers_change_is_undone(db_session):
    savepoint = await db_session.begin_nested()
    audit_log = await get_audit_service(db_session).record(action="test.undone")
    audit_id = audit_log.id
    await savepoint.rollback()
    count = select(func.count()).select_from(AuditLog).where(AuditLog.id == audit_id)
    assert await db_session.scalar(count) == 0


async def test_record_saves_nan_as_null(db_session):
    """JSON has no NaN. It must not make the caller's change fail."""
    audit_log = await get_audit_service(db_session).record(
        action="test.nan", details={"score": float("nan")}
    )
    assert audit_log.details == {"score": None}
