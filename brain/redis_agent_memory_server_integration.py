"""Redis Agent Memory Server integration for OKTIMAS.

Native (not copied) adapter for Redis Agent Memory Server: a Redis-backed
memory server for AI agents with semantic search and session management.

License: RSALv2 / SSPL (upstream); OKTIMAS ships native adapter only.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _REDIS_AGENT_MEMORY_VERSION = version("redis-agent-memory")
except PackageNotFoundError:
    _REDIS_AGENT_MEMORY_VERSION = None


def is_redis_agent_memory_available() -> bool:
    return _REDIS_AGENT_MEMORY_VERSION is not None


def redis_agent_memory_server_get_info() -> dict:
    return {
        "name": "Redis Agent Memory Server",
        "repo": "https://github.com/redis/agent-memory-server",
        "license": "RSALv2/SSPL",
        "available": is_redis_agent_memory_available(),
        "version": _REDIS_AGENT_MEMORY_VERSION,
        "capabilities": ["session_memory", "long_term_memory", "semantic_search", "memory_extraction"],
        "note": "RSALv2/SSPL upstream not copied; native adapter only.",
    }


def redis_agent_memory_server_add_memory(text: str, namespace: str = "redis_agent_memory") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[redis_agent_memory] {text}", ns=namespace)


def redis_agent_memory_server_search_memory(query: str, namespace: str = "redis_agent_memory", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def redis_agent_memory_server_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "redis_agent_memory", k: int = 3):
    if op == "info":
        return redis_agent_memory_server_get_info()
    if op == "add":
        return redis_agent_memory_server_add_memory(text, namespace)
    if op == "search":
        return redis_agent_memory_server_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_redis_agent_memory_available", "redis_agent_memory_server_get_info",
           "redis_agent_memory_server_add_memory", "redis_agent_memory_server_search_memory",
           "redis_agent_memory_server_tool"]