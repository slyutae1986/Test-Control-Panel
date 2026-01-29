"""Redis queue implementation.

Why:
- MVP 先用 Redis list，成本最低，排障最简单
- 队列细节必须留在 infrastructure，不能污染 domain/app 的命名
"""

from __future__ import annotations

import json
from redis import Redis

from app.application.ports.queue import ExecutionQueue

QUEUE_API_EXECUTION = "queue:api_executions"


class RedisExecutionQueue(ExecutionQueue):
    def __init__(self, redis: Redis) -> None:
        # IMPORTANT: redis client should be process-level singleton (reuse pool)
        self._redis = redis

    def enqueue_api_execution(self, execution_id: str) -> None:
        queue_message = {"execution_id": execution_id}
        self._redis.lpush(QUEUE_API_EXECUTION, json.dumps(queue_message))
