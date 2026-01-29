from __future__ import annotations

from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request

from app.domain.execution import ExecutionMetrics, ExecutionStatus
from app.infrastructure.db.repositories import SqlExecutionRepository
from app.interfaces.http.dependencies import get_engine, get_redis, get_settings
from app.interfaces.http.security import verify_signed_request

router = APIRouter()


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@router.post("/executions/{execution_id}/_result", response_model=dict)
async def report_result(execution_id: str, request: Request) -> dict:
    repo = SqlExecutionRepository(get_engine())
    if repo.get(execution_id) is None:
        raise HTTPException(status_code=404, detail="Execution not found")

    body = await request.body()
    s = get_settings()

    verify_signed_request(
        request=request,
        body=body,
        secret=getattr(s, "executor_callback_secret", None),
        redis=get_redis(),
        clock_skew_seconds=int(getattr(s, "executor_callback_clock_skew_seconds", 300)),
    )

    payload: dict = await request.json()

    status_raw = str(payload.get("status", "ERROR"))
    try:
        status = ExecutionStatus(status_raw)
    except Exception:
        status = ExecutionStatus.ERROR

    m = payload.get("metrics") or {}
    metrics = ExecutionMetrics(
        total=int(m.get("total", 0)),
        passed=int(m.get("passed", 0)),
        failed=int(m.get("failed", 0)),
        skipped=int(m.get("skipped", 0)),
        duration_seconds=float(m.get("duration_seconds", 0.0)),
    )

    started_at_iso = None
    ended_at_iso = None
    if status == ExecutionStatus.RUNNING:
        started_at_iso = _now_iso()
    elif status in (ExecutionStatus.SUCCESS, ExecutionStatus.FAILED, ExecutionStatus.ERROR):
        ended_at_iso = _now_iso()

    # IMPORTANT: never trust executor to provide internal filesystem paths.
    report_url = payload.get("report_url")
    repo.update_status(
        execution_id=execution_id,
        status=status,
        metrics=metrics,
        report_url=report_url,
        started_at_iso=started_at_iso,
        ended_at_iso=ended_at_iso,
    )
    return {"ok": True}
