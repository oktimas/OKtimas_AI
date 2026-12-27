"""pinvou-agent integration for OKTIMAS.

pinvou-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Pinvou/pinvou-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PINVOU_AGENT_URL',)
_PINVOU_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PINVOU_AGENT_ENDPOINT = _val
        break
_PINVOU_AGENT_AVAILABLE = bool(_PINVOU_AGENT_ENDPOINT)
_PINVOU_AGENT_IMPORT_ERROR = None if _PINVOU_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pinvou-agent adapter"
)


_logger = logging.getLogger("oktimas.pinvou_agent")


def is_pinvou_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PINVOU_AGENT_AVAILABLE


def pinvou_agent_memory_add(text: str, namespace: str = "pinvou_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the pinvou-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pinvou_agent_memory_search(query: str, namespace: str = "pinvou_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for pinvou-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pinvou_agent_get_info() -> dict:
    """Return pinvou-agent integration info for discovery/registry."""
    return {
        "name": "pinvou-agent",
        "repo": "https://github.com/Pinvou/pinvou-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _PINVOU_AGENT_AVAILABLE,
        "load_error": _PINVOU_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pinvou_agent_available",
            "pinvou_agent_memory_add",
            "pinvou_agent_memory_search",
        ],
    }


__all__ = [
    "is_pinvou_agent_available",
    "pinvou_agent_memory_add",
    "pinvou_agent_memory_search",
    "pinvou_agent_get_info",
]

if _PINVOU_AGENT_AVAILABLE:
    _logger.info("pinvou-agent adapter configured")
else:
    _logger.debug("pinvou-agent adapter not configured")
