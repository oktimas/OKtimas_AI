"""agentgateway integration for OKTIMAS.

agentgateway (unverified) [1502] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentgateway/agentgateway

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTGATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTGATEWAY_ENDPOINT = _val
        break
_AGENTGATEWAY_AVAILABLE = bool(_AGENTGATEWAY_ENDPOINT)
_AGENTGATEWAY_IMPORT_ERROR = None if _AGENTGATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentgateway adapter"
)


_logger = logging.getLogger("oktimas.agentgateway")


def is_agentgateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTGATEWAY_AVAILABLE


def agentgateway_memory_add(text: str, namespace: str = "agentgateway") -> str:
    """Store a note in the OKTIMAS memory layer under the agentgateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentgateway_memory_search(query: str, namespace: str = "agentgateway", k: int = 3) -> list:
    """Search OKTIMAS memory for agentgateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentgateway_get_info() -> dict:
    """Return agentgateway integration info for discovery/registry."""
    return {
        "name": "agentgateway",
        "repo": "https://github.com/agentgateway/agentgateway",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTGATEWAY_AVAILABLE,
        "load_error": _AGENTGATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentgateway_available",
            "agentgateway_memory_add",
            "agentgateway_memory_search",
        ],
    }


__all__ = [
    "is_agentgateway_available",
    "agentgateway_memory_add",
    "agentgateway_memory_search",
    "agentgateway_get_info",
]

if _AGENTGATEWAY_AVAILABLE:
    _logger.info("agentgateway adapter configured")
else:
    _logger.debug("agentgateway adapter not configured")
