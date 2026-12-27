"""floe-agent integration for OKTIMAS.

floe-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JiangNanGenius/floe-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLOE_AGENT_URL',)
_FLOE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLOE_AGENT_ENDPOINT = _val
        break
_FLOE_AGENT_AVAILABLE = bool(_FLOE_AGENT_ENDPOINT)
_FLOE_AGENT_IMPORT_ERROR = None if _FLOE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the floe-agent adapter"
)


_logger = logging.getLogger("oktimas.floe_agent")


def is_floe_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLOE_AGENT_AVAILABLE


def floe_agent_memory_add(text: str, namespace: str = "floe_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the floe-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def floe_agent_memory_search(query: str, namespace: str = "floe_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for floe-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def floe_agent_get_info() -> dict:
    """Return floe-agent integration info for discovery/registry."""
    return {
        "name": "floe-agent",
        "repo": "https://github.com/JiangNanGenius/floe-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLOE_AGENT_AVAILABLE,
        "load_error": _FLOE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_floe_agent_available",
            "floe_agent_memory_add",
            "floe_agent_memory_search",
        ],
    }


__all__ = [
    "is_floe_agent_available",
    "floe_agent_memory_add",
    "floe_agent_memory_search",
    "floe_agent_get_info",
]

if _FLOE_AGENT_AVAILABLE:
    _logger.info("floe-agent adapter configured")
else:
    _logger.debug("floe-agent adapter not configured")
