from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query

from app.application.services.execution_service import CreateExecutionRequest
from app.interfaces.http.dependencies import get_execution_service
from app.interfaces.http.schemas import (
    CreateExecutionBody,
    ExecutionResponse,
)

router = APIRouter()


@router.post("/executions", response_model=ExecutionResponse)
def create_execution(body: CreateExecutionBody, service=Depends(get_execution_service)) -> ExecutionResponse:
    record = service.create(
        CreateExecutionRequest(
            project_key=body.project_key,
            environment_key=body.environment_key,
            test_suite_key=body.test_suite_key,
        )
    )
    return ExecutionResponse(**_to_dto(record))


@router.get("/executions", response_model=list[ExecutionResponse])
def list_executions(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    service=Depends(get_execution_service),
) -> list[ExecutionResponse]:
    records = service.list(limit=limit, offset=offset)
    return [ExecutionResponse(**_to_dto(r)) for r in records]


@router.get("/executions/{execution_id}", response_model=ExecutionResponse)
def get_execution(execution_id: str, service=Depends(get_execution_service)) -> ExecutionResponse:
    record = service.get(execution_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Execution not found")
    return ExecutionResponse(**_to_dto(record))


def _to_dto(record) -> dict:
    # IMPORTANT: do NOT expose internal paths
    return {
        "execution_id": record.execution_id,
        "project_key": record.project_key,
        "environment_key": record.environment_key,
        "test_suite_key": record.test_suite_key,
        "status": record.status.value if hasattr(record.status, "value") else record.status,
        "created_at_iso": record.created_at_iso,
        "started_at_iso": record.started_at_iso,
        "ended_at_iso": record.ended_at_iso,
        "metrics": record.metrics,
        "report_url": record.report_url,
    }
