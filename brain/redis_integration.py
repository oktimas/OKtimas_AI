"""Redis integration for OKtimas — In-memory store support.

Provides OKtimas-native access to Redis in-memory store.
"""
from __future__ import annotations

import os
import json
import re
from typing import Any
import warnings

_REDIS_AVAILABLE = False
try:
    import redis
    _REDIS_AVAILABLE = True
except Exception:
    _REDIS_AVAILABLE = False
    warnings.warn(
        "redis not installed. "
        "Install with: pip install redis"
    )

from brain import memory_layer as ml


def is_redis_available() -> bool:
    """Check if redis is available."""
    return _REDIS_AVAILABLE


def get_redis_status() -> str:
    """Get status of redis integration."""
    if _REDIS_AVAILABLE:
        return "🟡 Redis available"
    return "⚪ Redis not installed"


def redis_get_info() -> dict:
    """Return Redis integration info for discovery/registry."""
    return {
        "name": "Redis",
        "repo": "https://github.com/redis/redis",
        "server_license": "Redis 8+: RSALv2/SSPLv1/AGPLv3; Redis 7.2 and earlier: BSD-3-Clause",
        "source_vendored": False,
        "available": _REDIS_AVAILABLE,
        "status": get_redis_status(),
        "server_reachable": None,
        "capabilities": [
            "is_redis_available",
            "redis_memory_add",
            "redis_memory_search",
            "redis_record_output",
            "ping",
            "get",
            "set",
            "delete",
        ],
    }


def redis_memory_add(text: str, namespace: str = "redis") -> str:
    """Add memory using Redis format."""
    full_text = f"[redis] {text}"
    return ml.mem_add(full_text, ns=namespace)


def redis_memory_search(query: str, namespace: str = "redis", k: int = 3) -> list:
    """Search memory using Redis query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def redis_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[redis] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def _client(host: str, port: int, db: int, timeout: float):
    if not _REDIS_AVAILABLE:
        raise RuntimeError("Redis client is unavailable; install the optional `redis` extra")
    if host not in {"localhost", "127.0.0.1", "::1"}:
        raise PermissionError("Redis adapter permits loopback connections only")
    if isinstance(port, bool) or not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("port must be between 1 and 65535")
    if isinstance(db, bool) or not isinstance(db, int) or not 0 <= db <= 15:
        raise ValueError("db must be between 0 and 15")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= 10:
        raise ValueError("timeout must be greater than 0 and at most 10 seconds")
    if os.environ.get("REDIS_PASSWORD"):
        raise PermissionError("REDIS_PASSWORD is blocked; configure an approved OS-vault provider")
    return redis.Redis(
        host=host,
        port=port,
        db=db,
        socket_connect_timeout=float(timeout),
        socket_timeout=float(timeout),
        decode_responses=True,
    )


def redis_tool(
    op: str = "info",
    key: str = "",
    value: Any = None,
    namespace: str = "oktimas",
    ttl_seconds: int = 3600,
    approved: bool = False,
    host: str = "127.0.0.1",
    port: int = 6379,
    db: int = 0,
    timeout: float = 3.0,
) -> dict[str, Any]:
    if op == "info":
        return redis_get_info()
    if op not in {"ping", "get", "set", "delete"}:
        raise ValueError("op must be one of: info, ping, get, set, delete")
    if op in {"get", "set", "delete"} and approved is not True:
        raise PermissionError(f"Redis {op} requires approved=True")
    redis_key = ""
    if op != "ping":
        if not isinstance(namespace, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", namespace):
            raise ValueError("namespace contains invalid characters")
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_.:-]{1,200}", key):
            raise ValueError("key contains invalid characters")
        redis_key = f"oktimas:{namespace}:{key}"
    if op == "set":
        if isinstance(ttl_seconds, bool) or not isinstance(ttl_seconds, int) or not 1 <= ttl_seconds <= 31_536_000:
            raise ValueError("ttl_seconds must be between 1 and 31536000")
        try:
            serialized = json.dumps(
                value, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("value must be valid JSON with finite numbers") from exc
        if len(serialized.encode("utf-8")) > 1_048_576:
            raise ValueError("value exceeds the 1 MiB limit")
    client = _client(host, port, db, timeout)
    if op == "ping":
        return {"ping": bool(client.ping())}
    if op == "get":
        raw = client.get(redis_key)
        if raw is None:
            return {"found": False, "key": redis_key}
        if len(raw.encode("utf-8")) > 1_048_576:
            raise ValueError("stored Redis value exceeds the 1 MiB read limit")
        try:
            decoded = json.loads(raw)
        except json.JSONDecodeError:
            decoded = raw
        return {"found": True, "key": redis_key, "value": decoded}
    if op == "set":
        changed = bool(client.set(redis_key, serialized, ex=ttl_seconds))
        return {"stored": changed, "key": redis_key, "ttl_seconds": ttl_seconds}
    deleted = int(client.delete(redis_key))
    return {"deleted": deleted == 1, "key": redis_key}
