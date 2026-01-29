from __future__ import annotations

from dataclasses import dataclass

from app.application.ports.queue import ExecutionQueue
from app.application.ports.repositories import ExecutionRepository
from app.domain.execution import ExecutionRecord


@dataclass(frozen=True)
class CreateExecutionRequest:
    project_key: str
    environment_key: str
    test_suite_key: str


class ExecutionService:
    def __init__(self, repo: ExecutionRepository, queue: ExecutionQueue) -> None:
        self._repo = repo
        self._queue = queue

    # -------------------------
    # Compatibility / Stable API
    # -------------------------
    def list(self, limit: int = 50, offset: int = 0) -> list[ExecutionRecord]:
        return self.list_executions(limit=limit, offset=offset)

    def get(self, execution_id: str) -> ExecutionRecord | None:
        return self.get_execution(execution_id)

    def create(self, req: CreateExecutionRequest) -> ExecutionRecord:
        # 兼容你路由里调用的 service.create(...)
        return self.create_api_execution(
            project_key=req.project_key,
            environment_key=req.environment_key,
            test_suite_key=req.test_suite_key,
        )

    # -------------------------
    # Domain specific methods
    # -------------------------
    def list_executions(self, limit: int = 50, offset: int = 0) -> list[ExecutionRecord]:
        return self._repo.list(limit=limit, offset=offset)

    def get_execution(self, execution_id: str) -> ExecutionRecord | None:
        return self._repo.get(execution_id)

    def create_api_execution(self, project_key: str, environment_key: str, test_suite_key: str) -> ExecutionRecord:
        record = self._repo.create(
            project_key=project_key,
            environment_key=environment_key,
            test_suite_key=test_suite_key,
        )
        # 先入库再入队，保证可追溯；队列失败也不会丢 execution 记录
        self._queue.enqueue_api_execution(record.execution_id)
        return record
