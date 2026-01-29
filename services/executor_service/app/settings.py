from __future__ import annotations

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Executor settings loaded from environment variables.

    Design:
    - keep config in env (compose/.env/secret manager), not hard-coded
    - provide safe local defaults to reduce "can't even boot" friction
    """
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")

    # Redis for queue/heartbeat
    executor_redis_url: str = "redis://redis:6379/0"

    # Platform service base URL (inside docker network)
    platform_api_base: str = "http://platform_service:8000"

    # Worker identity & timings
    worker_id: str = "worker-1"
    poll_timeout: int = 30
    heartbeat_interval: int = 10
    heartbeat_ttl: int = 30

    # Engine
    engine_root: str = "/engine"
    # ✅ 关键：直接用 engine.runner 当入口，不引入 run_test.py 这种临时脚本债务
    # 由 engine 负责解析 testset -> pytest marker/paths（你后面再演进也不影响 executor）
    engine_cmd_template: str = "python -m engine.runner --testset {test_suite_key}"

    # Callback auth（先留接口，不强制；后面你要做签名再补）
    callback_secret: str = ""


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
