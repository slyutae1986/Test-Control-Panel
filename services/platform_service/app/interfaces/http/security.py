from __future__ import annotations

import hashlib
import hmac
import time
from fastapi import HTTPException, Request
from redis import Redis


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_signed_request(
    *,
    request: Request,
    body: bytes,
    secret: str | None,
    redis: Redis,
    clock_skew_seconds: int = 300,
) -> None:
    """
    HMAC signing scheme (executor -> platform callback)

    Required headers:
      X-Timestamp: unix seconds
      X-Nonce: random
      X-Signature: hex(hmac_sha256(secret, canonical))

    canonical:
      METHOD \\n PATH \\n sha256(body) \\n timestamp \\n nonce
    """
    if not secret:
        raise HTTPException(status_code=500, detail="Executor callback secret not configured")

    ts = request.headers.get("X-Timestamp")
    nonce = request.headers.get("X-Nonce")
    sig = request.headers.get("X-Signature")

    if not ts or not nonce or not sig:
        raise HTTPException(status_code=401, detail="Missing signature headers")

    try:
        ts_i = int(ts)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-Timestamp")

    now = int(time.time())
    if abs(now - ts_i) > int(clock_skew_seconds):
        raise HTTPException(status_code=401, detail="Timestamp out of window")

    # Anti-replay (nonce uniqueness within window)
    nonce_key = f"nonce:executor:{ts}:{nonce}"
    ok = redis.set(nonce_key, "1", nx=True, ex=int(clock_skew_seconds) + 10)
    if not ok:
        raise HTTPException(status_code=409, detail="Replay detected")

    body_hash = _sha256_hex(body)
    canonical = f"{request.method.upper()}\n{request.url.path}\n{body_hash}\n{ts}\n{nonce}".encode("utf-8")
    expected = hmac.new(secret.encode("utf-8"), canonical, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected, sig):
        raise HTTPException(status_code=401, detail="Invalid signature")
