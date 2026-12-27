"""cfo-agent integration for OKTIMAS.

cfo-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mutonby/cfo-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CFO_AGENT_URL',)
_CFO_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CFO_AGENT_ENDPOINT = _val
        break
_CFO_AGENT_AVAILABLE = bool(_CFO_AGENT_ENDPOINT)
_CFO_AGENT_IMPORT_ERROR = None if _CFO_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cfo-agent adapter"
)


_logger = logging.getLogger("oktimas.cfo_agent")


def is_cfo_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CFO_AGENT_AVAILABLE


def cfo_agent_memory_add(text: str, namespace: str = "cfo_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the cfo-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cfo_agent_memory_search(query: str, namespace: str = "cfo_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for cfo-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cfo_agent_get_info() -> dict:
    """Return cfo-agent integration info for discovery/registry."""
    return {
        "name": "cfo-agent",
        "repo": "https://github.com/mutonby/cfo-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _CFO_AGENT_AVAILABLE,
        "load_error": _CFO_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cfo_agent_available",
            "cfo_agent_memory_add",
            "cfo_agent_memory_search",
        ],
    }


__all__ = [
    "is_cfo_agent_available",
    "cfo_agent_memory_add",
    "cfo_agent_memory_search",
    "cfo_agent_get_info",
]

if _CFO_AGENT_AVAILABLE:
    _logger.info("cfo-agent adapter configured")
else:
    _logger.debug("cfo-agent adapter not configured")
