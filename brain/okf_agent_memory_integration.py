"""OKF-Agent-Memory integration for OKTIMAS.

OKF-Agent-Memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/okf-memory/okf-agent-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OKF_AGENT_MEMORY_URL',)
_OKF_AGENT_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OKF_AGENT_MEMORY_ENDPOINT = _val
        break
_OKF_AGENT_MEMORY_AVAILABLE = bool(_OKF_AGENT_MEMORY_ENDPOINT)
_OKF_AGENT_MEMORY_IMPORT_ERROR = None if _OKF_AGENT_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OKF-Agent-Memory adapter"
)


_logger = logging.getLogger("oktimas.okf_agent_memory")


def is_okf_agent_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OKF_AGENT_MEMORY_AVAILABLE


def okf_agent_memory_memory_add(text: str, namespace: str = "okf_agent_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the OKF-Agent-Memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def okf_agent_memory_memory_search(query: str, namespace: str = "okf_agent_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for OKF-Agent-Memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def okf_agent_memory_get_info() -> dict:
    """Return OKF-Agent-Memory integration info for discovery/registry."""
    return {
        "name": "OKF-Agent-Memory",
        "repo": "https://github.com/okf-memory/okf-agent-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _OKF_AGENT_MEMORY_AVAILABLE,
        "load_error": _OKF_AGENT_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_okf_agent_memory_available",
            "okf_agent_memory_memory_add",
            "okf_agent_memory_memory_search",
        ],
    }


__all__ = [
    "is_okf_agent_memory_available",
    "okf_agent_memory_memory_add",
    "okf_agent_memory_memory_search",
    "okf_agent_memory_get_info",
]

if _OKF_AGENT_MEMORY_AVAILABLE:
    _logger.info("OKF-Agent-Memory adapter configured")
else:
    _logger.debug("OKF-Agent-Memory adapter not configured")
