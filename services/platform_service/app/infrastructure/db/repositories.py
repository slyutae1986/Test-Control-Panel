from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.domain.execution import ExecutionRecord
from app.infrastructure.db.models import Base, ExecutionModel


def _iso(dt: datetime | None) -> str | None:
    if dt is None:
        return None
    # ensure iso with timezone
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def init_db(engine: Engine) -> None:
    Base.metadata.create_all(bind=engine)


@dataclass(frozen=True)
class SqlExecutionRepository:
    engine: Engine

    def create(self, project_key: str, environment_key: str, test_suite_key: str) -> ExecutionRecord:
        with Session(self.engine) as session:
            m = ExecutionModel(
                project_key=project_key,
                environment_key=environment_key,
                test_suite_key=test_suite_key,
                status="queued",
                metrics={},
                report_url=None,
            )
            session.add(m)
            session.commit()
            session.refresh(m)
            return self._to_record(m)

    def get(self, execution_id: str) -> ExecutionRecord | None:
        with Session(self.engine) as session:
            m = session.get(ExecutionModel, execution_id)
            return None if m is None else self._to_record(m)

    def list(self, limit: int = 50, offset: int = 0) -> list[ExecutionRecord]:
        with Session(self.engine) as session:
            stmt = (
                select(ExecutionModel)
                .order_by(ExecutionModel.created_at.desc())
                .limit(limit)
                .offset(offset)
            )
            rows = session.execute(stmt).scalars().all()
            return [self._to_record(m) for m in rows]

    @staticmethod
    def _to_record(m: ExecutionModel) -> ExecutionRecord:
        # 这里按你领域对象字段来对齐
        return ExecutionRecord(
            execution_id=m.execution_id,
            project_key=m.project_key,
            environment_key=m.environment_key,
            test_suite_key=m.test_suite_key,
            status=m.status,
            created_at_iso=_iso(m.created_at),
            started_at_iso=_iso(m.started_at),
            ended_at_iso=_iso(m.ended_at),
            metrics=m.metrics or {},
            report_url=m.report_url,
        )
