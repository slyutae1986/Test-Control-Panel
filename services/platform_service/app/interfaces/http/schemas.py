from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class ExecutionCreateRequest(BaseModel):
    """Create an execution and enqueue it for executor_service."""

    project_key: str = Field(..., min_length=1)
    environment_key: str = Field(..., min_length=1)
    test_suite_key: str = Field(..., min_length=1)


class ExecutionCreateResponse(BaseModel):
    execution_id: str = Field(..., min_length=1)


class ExecutionResponse(BaseModel):
    """Public DTO for execution. Keep it stable and API-friendly."""

    execution_id: str
    project_key: str
    environment_key: str
    test_suite_key: str

    # status is string for API stability (domain may use Enum)
    status: str

    # ISO8601 strings; started/ended can be None for pending/running states
    created_at_iso: str
    started_at_iso: Optional[str] = None
    ended_at_iso: Optional[str] = None

    # optional fields
    metrics: Optional[Dict[str, Any]] = None
    report_url: Optional[str] = None
