"""Audit rows can be added, but never changed or deleted."""

import pytest
from sqlalchemy import delete, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError

from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository


@pytest.fixture
async def audit_log(db_session):
    return await AuditLogRepository(db_session).create({"action": "test.created", "details": {}})


async def assert_row_unchanged(session, audit_id):
    session.expire_all()
    action = await session.scalar(select(AuditLog.action).where(AuditLog.id == audit_id))
    assert action == "test.created"


async def test_editing_an_audit_object_is_blocked(db_session, audit_log):
    audit_id = audit_log.id
    with pytest.raises(IntegrityError, match="append-only"):
        async with db_session.begin_nested():
            audit_log.action = "test.changed"
            await db_session.flush()
    await assert_row_unchanged(db_session, audit_id)


async def test_deleting_an_audit_object_is_blocked(db_session, audit_log):
    audit_id = audit_log.id
    with pytest.raises(IntegrityError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.delete(audit_log)
            await db_session.flush()
    await assert_row_unchanged(db_session, audit_id)


@pytest.mark.parametrize(
    "statement",
    [
        update(AuditLog).values(action="test.changed"),
        delete(AuditLog),
        text("UPDATE audit_logs SET action = 'test.changed'"),
        text("DELETE FROM audit_logs"),
        text("TRUNCATE audit_logs"),
    ],
    ids=["bulk-update", "bulk-delete", "raw-update", "raw-delete", "truncate"],
)
async def test_statements_that_change_audit_rows_are_blocked(db_session, audit_log, statement):
    audit_id = audit_log.id
    with pytest.raises(IntegrityError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.execute(statement)
    await assert_row_unchanged(db_session, audit_id)


async def test_upsert_over_an_audit_row_is_blocked(db_session, audit_log):
    audit_id = audit_log.id
    statement = (
        insert(AuditLog)
        .values(id=audit_id, action="test.changed")
        .on_conflict_do_update(index_elements=["id"], set_={"action": "test.changed"})
    )
    with pytest.raises(IntegrityError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.execute(statement)
    await assert_row_unchanged(db_session, audit_id)


def test_audit_repository_has_no_update_or_delete():
    assert not hasattr(AuditLogRepository, "update")
    assert not hasattr(AuditLogRepository, "delete")
