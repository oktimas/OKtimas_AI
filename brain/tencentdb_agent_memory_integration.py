"""TencentDB-Agent-Memory integration for OKTIMAS.

TencentDB-Agent-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TencentCloud/TencentDB-Agent-Memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENCENTDB_AGENT_MEMORY_URL',)
_TENCENTDB_AGENT_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENCENTDB_AGENT_MEMORY_ENDPOINT = _val
        break
_TENCENTDB_AGENT_MEMORY_AVAILABLE = bool(_TENCENTDB_AGENT_MEMORY_ENDPOINT)
_TENCENTDB_AGENT_MEMORY_IMPORT_ERROR = None if _TENCENTDB_AGENT_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TencentDB-Agent-Memory adapter"
)


_logger = logging.getLogger("oktimas.tencentdb_agent_memory")


def is_tencentdb_agent_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENCENTDB_AGENT_MEMORY_AVAILABLE


def tencentdb_agent_memory_memory_add(text: str, namespace: str = "tencentdb_agent_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the TencentDB-Agent-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tencentdb_agent_memory_memory_search(query: str, namespace: str = "tencentdb_agent_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for TencentDB-Agent-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tencentdb_agent_memory_get_info() -> dict:
    """Return TencentDB-Agent-Memory integration info for discovery/registry."""
    return {
        "name": "TencentDB-Agent-Memory",
        "repo": "https://github.com/TencentCloud/TencentDB-Agent-Memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENCENTDB_AGENT_MEMORY_AVAILABLE,
        "load_error": _TENCENTDB_AGENT_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tencentdb_agent_memory_available",
            "tencentdb_agent_memory_memory_add",
            "tencentdb_agent_memory_memory_search",
        ],
    }


__all__ = [
    "is_tencentdb_agent_memory_available",
    "tencentdb_agent_memory_memory_add",
    "tencentdb_agent_memory_memory_search",
    "tencentdb_agent_memory_get_info",
]

if _TENCENTDB_AGENT_MEMORY_AVAILABLE:
    _logger.info("TencentDB-Agent-Memory adapter configured")
else:
    _logger.debug("TencentDB-Agent-Memory adapter not configured")
