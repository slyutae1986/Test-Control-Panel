from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.interfaces.http.dependencies import get_engine, get_redis
from app.infrastructure.queue.redis_queue import QUEUE_API_EXECUTION

router = APIRouter()


@router.get("/system/health", response_model=dict)
def system_health() -> dict:
    """
    最小健康检查：
    - API
    - DB
    - Redis
    - Queue depth
    - Executor 心跳数
    """
    engine = get_engine()
    r = get_redis()

    db_ok = True
    try:
        with Session(engine) as s:
            s.execute(text("select 1"))
    except Exception:
        db_ok = False

    redis_ok = True
    queue_depth = -1
    workers_online = 0
    try:
        r.ping()
        queue_depth = r.llen(QUEUE_API_EXECUTION)
        workers_online = len(r.keys("worker:*:heartbeat"))
    except Exception:
        redis_ok = False

    return {
        "platform_api": "OK",
        "db": "OK" if db_ok else "DOWN",
        "redis": "OK" if redis_ok else "DOWN",
        "queue_depth": queue_depth,
        "executor_workers_online": workers_online,
    }
