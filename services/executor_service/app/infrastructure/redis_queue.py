from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Optional

from redis import Redis

QUEUE_API_EXECUTION = "queue:api_executions"


@dataclass(frozen=True)
class QueueMessage:
    execution_id: str


class RedisQueue:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    def pop_execution(self, timeout_seconds: int) -> Optional[QueueMessage]:
        item = self._redis.brpop(QUEUE_API_EXECUTION, timeout=timeout_seconds)
        if not item:
            return None

        _, raw = item
        try:
            if isinstance(raw, (bytes, bytearray)):
                raw = raw.decode("utf-8", errors="replace")
            payload = json.loads(raw)
            return QueueMessage(execution_id=str(payload["execution_id"]))
        except Exception:
            return None
