"""waku-agent integration for OKTIMAS.

waku-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ShenSeanChen/waku-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAKU_AGENT_URL',)
_WAKU_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAKU_AGENT_ENDPOINT = _val
        break
_WAKU_AGENT_AVAILABLE = bool(_WAKU_AGENT_ENDPOINT)
_WAKU_AGENT_IMPORT_ERROR = None if _WAKU_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the waku-agent adapter"
)


_logger = logging.getLogger("oktimas.waku_agent")


def is_waku_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAKU_AGENT_AVAILABLE


def waku_agent_memory_add(text: str, namespace: str = "waku_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the waku-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def waku_agent_memory_search(query: str, namespace: str = "waku_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for waku-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def waku_agent_get_info() -> dict:
    """Return waku-agent integration info for discovery/registry."""
    return {
        "name": "waku-agent",
        "repo": "https://github.com/ShenSeanChen/waku-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAKU_AGENT_AVAILABLE,
        "load_error": _WAKU_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_waku_agent_available",
            "waku_agent_memory_add",
            "waku_agent_memory_search",
        ],
    }


__all__ = [
    "is_waku_agent_available",
    "waku_agent_memory_add",
    "waku_agent_memory_search",
    "waku_agent_get_info",
]

if _WAKU_AGENT_AVAILABLE:
    _logger.info("waku-agent adapter configured")
else:
    _logger.debug("waku-agent adapter not configured")
