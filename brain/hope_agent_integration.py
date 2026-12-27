"""hope-agent integration for OKTIMAS.

hope-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shiwenwen/hope-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOPE_AGENT_URL',)
_HOPE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOPE_AGENT_ENDPOINT = _val
        break
_HOPE_AGENT_AVAILABLE = bool(_HOPE_AGENT_ENDPOINT)
_HOPE_AGENT_IMPORT_ERROR = None if _HOPE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hope-agent adapter"
)


_logger = logging.getLogger("oktimas.hope_agent")


def is_hope_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOPE_AGENT_AVAILABLE


def hope_agent_memory_add(text: str, namespace: str = "hope_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the hope-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hope_agent_memory_search(query: str, namespace: str = "hope_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for hope-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hope_agent_get_info() -> dict:
    """Return hope-agent integration info for discovery/registry."""
    return {
        "name": "hope-agent",
        "repo": "https://github.com/shiwenwen/hope-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOPE_AGENT_AVAILABLE,
        "load_error": _HOPE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hope_agent_available",
            "hope_agent_memory_add",
            "hope_agent_memory_search",
        ],
    }


__all__ = [
    "is_hope_agent_available",
    "hope_agent_memory_add",
    "hope_agent_memory_search",
    "hope_agent_get_info",
]

if _HOPE_AGENT_AVAILABLE:
    _logger.info("hope-agent adapter configured")
else:
    _logger.debug("hope-agent adapter not configured")
