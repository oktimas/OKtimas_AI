"""lemon agent integration for OKTIMAS.

lemon agent (MIT) [32] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/felixbrock/lemon-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEMON_AGENT_URL',)
_LEMON_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEMON_AGENT_ENDPOINT = _val
        break
_LEMON_AGENT_AVAILABLE = bool(_LEMON_AGENT_ENDPOINT)
_LEMON_AGENT_IMPORT_ERROR = None if _LEMON_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lemon agent adapter"
)


_logger = logging.getLogger("oktimas.lemon_agent")


def is_lemon_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEMON_AGENT_AVAILABLE


def lemon_agent_memory_add(text: str, namespace: str = "lemon_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the lemon agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lemon_agent_memory_search(query: str, namespace: str = "lemon_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for lemon agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lemon_agent_get_info() -> dict:
    """Return lemon agent integration info for discovery/registry."""
    return {
        "name": "lemon agent",
        "repo": "https://github.com/felixbrock/lemon-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _LEMON_AGENT_AVAILABLE,
        "load_error": _LEMON_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lemon_agent_available",
            "lemon_agent_memory_add",
            "lemon_agent_memory_search",
        ],
    }


__all__ = [
    "is_lemon_agent_available",
    "lemon_agent_memory_add",
    "lemon_agent_memory_search",
    "lemon_agent_get_info",
]

if _LEMON_AGENT_AVAILABLE:
    _logger.info("lemon agent adapter configured")
else:
    _logger.debug("lemon agent adapter not configured")
