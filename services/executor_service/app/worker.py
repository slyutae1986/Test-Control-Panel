from __future__ import annotations

import json
import logging
import os
import time
from dataclasses import asdict

import httpx
import redis

from app.settings import get_settings
from app.infrastructure.redis_queue import RedisQueue
from app.infrastructure.engine_executor import build_engine_cmd, run_engine_command

logger = logging.getLogger("executor.worker")
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)


def get_redis() -> redis.Redis:
    s = get_settings()
    return redis.from_url(s.executor_redis_url, decode_responses=False)


def get_http() -> httpx.Client:
    s = get_settings()
    # base_url 必须是平台服务的 service name
    return httpx.Client(base_url=s.platform_api_base, timeout=30.0)


def heartbeat(r: redis.Redis) -> None:
    s = get_settings()
    key = f"worker:{s.worker_id}:heartbeat"
    value = str(int(time.time()))
    r.set(name=key, value=value, ex=s.heartbeat_ttl)
    logger.info("heartbeat set key=%s value=%s ttl=%s", key, value, s.heartbeat_ttl)


def post_result(http: httpx.Client, execution_id: str, payload: dict) -> None:
    # ✅ 关键：平台路由是 /executions/{execution_id}/_result
    url = f"/executions/{execution_id}/_result"
    resp = http.post(url, json=payload)
    try:
        resp.raise_for_status()
    except Exception:
        logger.error("result callback failed status=%s body=%s", resp.status_code, resp.text)
        raise


def run_one(execution_id: str, http: httpx.Client) -> None:
    s = get_settings()

    logger.info("run_one start execution_id=%s", execution_id)

    # 这里你将来可以先 GET /executions/{id} 拿 test_suite_key/env_key 等
    # 先按你现有数据结构：队列里只有 execution_id，因此这里直接用 execution_id 当 key 不行。
    # ✅ 最低债务做法：让 platform_service 在 callback payload 里只认 execution_id + 结果；
    #    engine 的 test_suite_key 先由 worker 用“默认值”或后续你再补 GET。
    #
    # 现在先用一个保底：test_suite_key = "execute_smoke_cases"
    test_suite_key = "execute_smoke_cases"

    cmd = build_engine_cmd(s.engine_cmd_template, test_suite_key=test_suite_key)
    logger.info("engine cmd prepared execution_id=%s cmd=%s workdir=%s", execution_id, cmd, s.engine_root)

    result = run_engine_command(cmd=cmd, workdir=s.engine_root)

    payload = {
        "execution_id": execution_id,
        "status": "PASSED" if result.exit_code == 0 else "FAILED",
        "exit_code": result.exit_code,
        "duration_seconds": result.duration_seconds,
        "stdout": result.stdout[-20000:],  # 防止太大
        "stderr": result.stderr[-20000:],
    }

    logger.info(
        "engine done execution_id=%s exit_code=%s duration=%.2fs",
        execution_id,
        result.exit_code,
        result.duration_seconds,
    )

    post_result(http=http, execution_id=execution_id, payload=payload)
    logger.info("run_one finished execution_id=%s", execution_id)


def main() -> None:
    s = get_settings()

    logger.info(
        "worker boot worker_id=%s redis_url=%s platform_api_base=%s engine_root=%s poll_timeout=%s heartbeat_interval=%s",
        s.worker_id,
        s.executor_redis_url,
        s.platform_api_base,
        s.engine_root,
        s.poll_timeout,
        s.heartbeat_interval,
    )

    r = get_redis()
    q = RedisQueue(r)
    http = get_http()

    last_hb = 0.0
    while True:
        now = time.time()
        if now - last_hb >= s.heartbeat_interval:
            heartbeat(r)
            last_hb = now

        msg = q.pop_execution(timeout_seconds=s.poll_timeout)
        if not msg:
            logger.info("queue pop timeout (no message)")
            continue

        logger.info("queue got message execution_id=%s", msg.execution_id)

        try:
            run_one(execution_id=msg.execution_id, http=http)
        except Exception as e:
            logger.exception("run_one failed execution_id=%s err=%s", msg.execution_id, e)
            # 失败也尽量回传（避免平台一直 QUEUED）
            try:
                post_result(
                    http=http,
                    execution_id=msg.execution_id,
                    payload={
                        "execution_id": msg.execution_id,
                        "status": "FAILED",
                        "exit_code": 2,
                        "duration_seconds": 0.0,
                        "stdout": "",
                        "stderr": f"executor exception: {e}",
                    },
                )
            except Exception:
                logger.exception("result callback secondary failure execution_id=%s", msg.execution_id)


if __name__ == "__main__":
    main()