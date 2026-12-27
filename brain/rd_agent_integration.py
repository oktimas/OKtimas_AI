"""RD-Agent integration for OKTIMAS.

RD-Agent (unverified) [323] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/RD-Agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RD_AGENT_URL',)
_RD_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RD_AGENT_ENDPOINT = _val
        break
_RD_AGENT_AVAILABLE = bool(_RD_AGENT_ENDPOINT)
_RD_AGENT_IMPORT_ERROR = None if _RD_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RD-Agent adapter"
)


_logger = logging.getLogger("oktimas.rd_agent")


def is_rd_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RD_AGENT_AVAILABLE


def rd_agent_memory_add(text: str, namespace: str = "rd_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the RD-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rd_agent_memory_search(query: str, namespace: str = "rd_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for RD-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rd_agent_get_info() -> dict:
    """Return RD-Agent integration info for discovery/registry."""
    return {
        "name": "RD-Agent",
        "repo": "https://github.com/microsoft/RD-Agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _RD_AGENT_AVAILABLE,
        "load_error": _RD_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rd_agent_available",
            "rd_agent_memory_add",
            "rd_agent_memory_search",
        ],
    }


__all__ = [
    "is_rd_agent_available",
    "rd_agent_memory_add",
    "rd_agent_memory_search",
    "rd_agent_get_info",
]

if _RD_AGENT_AVAILABLE:
    _logger.info("RD-Agent adapter configured")
else:
    _logger.debug("RD-Agent adapter not configured")
