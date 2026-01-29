from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Sequence


@dataclass(frozen=True)
class ExecutionRecord:
    execution_id: str
    project_key: str
    environment_key: str
    test_suite_key: str
    status: str
    created_at_iso: str | None = None
    started_at_iso: str | None = None
    ended_at_iso: str | None = None
    metrics: dict | None = None
    report_url: str | None = None


class ExecutionRepository(Protocol):
    def create(
        self,
        *,
        execution_id: str,
        project_key: str,
        environment_key: str,
        test_suite_key: str,
        status: str,
    ) -> ExecutionRecord: ...

    def get(self, execution_id: str) -> ExecutionRecord | None: ...

    def list(self, *, limit: int = 50, offset: int = 0) -> Sequence[ExecutionRecord]: ...
