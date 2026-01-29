from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.interfaces.http.dependencies import get_engine, get_redis
from app.infrastructure.db.models import ExecutionRow

router = APIRouter()

CACHE_TTL_SECONDS = 15  # 首页容忍短暂缓存


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@router.get("/dashboard/summary", response_model=dict)
def dashboard_summary(
    project_key: str | None = Query(default=None),
    environment_key: str | None = Query(default=None),
) -> dict:
    """
    首页 summary（最小可用）：
    - running / queued 数量
    - 最近 24h 失败数
    - 最近 24h 通过率（基于 metrics）
    - 最近 10 条 execution
    """
    cache_key = f"dashboard:summary:{project_key}:{environment_key}"
    r = get_redis()

    cached = r.get(cache_key)
    if cached:
        return json.loads(cached)

    engine = get_engine()
    with Session(engine) as session:
        base_filters = []
        if project_key:
            base_filters.append(ExecutionRow.project_key == project_key)
        if environment_key:
            base_filters.append(ExecutionRow.environment_key == environment_key)

        running_count = session.execute(
            select(func.count()).where(
                *base_filters,
                ExecutionRow.status == "RUNNING",
            )
        ).scalar_one()

        queued_count = session.execute(
            select(func.count()).where(
                *base_filters,
                ExecutionRow.status == "QUEUED",
            )
        ).scalar_one()

        since = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

        failed_24h = session.execute(
            select(func.count()).where(
                *base_filters,
                ExecutionRow.status == "FAILED",
                ExecutionRow.created_at_iso >= since,
            )
        ).scalar_one()

        rows_24h = session.execute(
            select(ExecutionRow).where(
                *base_filters,
                ExecutionRow.created_at_iso >= since,
            )
        ).scalars().all()

        total = 0
        passed = 0
        for row in rows_24h:
            m = row.metrics or {}
            total += int(m.get("total", 0))
            passed += int(m.get("passed", 0))

        pass_rate_24h = (passed / total) if total > 0 else 0.0

        last_rows = session.execute(
            select(ExecutionRow)
            .where(*base_filters)
            .order_by(ExecutionRow.created_at_iso.desc())
            .limit(10)
        ).scalars().all()

        last_executions = [
            {
                "execution_id": r.execution_id,
                "project_key": r.project_key,
                "environment_key": r.environment_key,
                "test_suite_key": r.test_suite_key,
                "status": r.status,
                "created_at_iso": r.created_at_iso,
                "started_at_iso": r.started_at_iso,
                "ended_at_iso": r.ended_at_iso,
                "metrics": r.metrics or {},
            }
            for r in last_rows
        ]

    result = {
        "running_count": int(running_count),
        "queued_count": int(queued_count),
        "failed_24h": int(failed_24h),
        "pass_rate_24h": float(pass_rate_24h),
        "last_executions": last_executions,
        "updated_at_iso": _now_iso(),
        "cache_ttl_seconds": CACHE_TTL_SECONDS,
    }

    r.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(result))
    return result
