"""Queue port.

Why:
- 应用层只关心“把测试执行送去执行器”
- Redis/RabbitMQ/Celery 细节必须隔离在 infrastructure
"""

from __future__ import annotations

from typing import Protocol


class ExecutionQueue(Protocol):
    def enqueue_api_execution(self, execution_id: str) -> None: ...
