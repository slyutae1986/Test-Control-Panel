from __future__ import annotations

from functools import lru_cache

from redis import Redis
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

from app.application.services.execution_service import ExecutionService
from app.infrastructure.db.repositories import SqlExecutionRepository, init_db
from app.infrastructure.queue.redis_queue import RedisExecutionQueue
from app.settings import Settings


@lru_cache
def get_settings() -> Settings:
    return Settings()


@lru_cache
def get_engine() -> Engine:
    s = get_settings()
    engine = create_engine(s.database_url, pool_pre_ping=True)
    init_db(engine)  # 自动建表（metadata.create_all）
    return engine


@lru_cache
def get_redis() -> Redis:
    s = get_settings()
    # decode_responses=True 让你日志/调试更舒服（拿到 str 而不是 bytes）
    return Redis.from_url(s.redis_url, decode_responses=True)


def get_execution_service() -> ExecutionService:
    engine = get_engine()
    redis = get_redis()
    repo = SqlExecutionRepository(engine)
    queue = RedisExecutionQueue(redis)
    return ExecutionService(repo=repo, queue=queue)
