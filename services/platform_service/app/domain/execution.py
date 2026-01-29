"""Execution domain model and status.

Why:
- 状态可追踪：平台必须持久化状态与关键指标
- 避免隐式状态：只靠一个 status 枚举推进生命周期
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class ExecutionStatus(str, Enum):
    QUEUED = "QUEUED"
    PREPARING = "PREPARING"
    RUNNING = "RUNNING"
    COLLECTING = "COLLECTING"
    FINISHED = "FINISHED"
    ERROR = "ERROR"
    CANCELED = "CANCELED"


@dataclass(frozen=True)
class ExecutionMetrics:
    total: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    duration_seconds: float = 0.0


class ExecutionModel(Base):
    """
    DB model (SQLAlchemy).
    注意：字段名必须覆盖 _to_record() 里访问到的 m.xxx
    """
    __tablename__ = "executions"

    # 主键：execution_id
    execution_id: Mapped[str] = mapped_column(String(64), primary_key=True)

    # 业务维度
    project_key: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    environment_key: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    test_suite_key: Mapped[str] = mapped_column(String(128), nullable=False, index=True)

    # 状态：先用字符串（queued/running/success/failed...），Domain 再转换
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)

    # 时间
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # JSON 指标：先用 dict，不要强类型，避免炸
    metrics: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)

    # 报告/产物
    report_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    artifacts_dir: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    config_snapshot_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
