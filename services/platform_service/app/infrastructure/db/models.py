from __future__ import annotations

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import uuid4

from sqlalchemy import DateTime, String, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.db.base import Base


class BaseDeclarativeModel(Base):
    __abstract__ = True


def _gen_execution_id() -> str:
    # 统一生成 execution_id，避免 create() 不传导致插入失败
    return uuid4().hex


class ExecutionModel(BaseDeclarativeModel):
    __tablename__ = "executions"

    # 你在 repositories.get() 里用的是 session.get(ExecutionModel, execution_id)
    # 所以这里必须让 execution_id 成为主键
    execution_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        default=_gen_execution_id,
    )

    project_key: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    environment_key: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    test_suite_key: Mapped[str] = mapped_column(String(128), index=True, nullable=False)

    status: Mapped[str] = mapped_column(String(32), index=True, nullable=False, default="queued")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        index=True,
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    metrics: Mapped[Dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    report_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
