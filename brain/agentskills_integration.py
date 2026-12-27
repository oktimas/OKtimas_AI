"""agentskills integration for OKTIMAS.

agentskills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentskills/agentskills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTSKILLS_URL',)
_AGENTSKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTSKILLS_ENDPOINT = _val
        break
_AGENTSKILLS_AVAILABLE = bool(_AGENTSKILLS_ENDPOINT)
_AGENTSKILLS_IMPORT_ERROR = None if _AGENTSKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentskills adapter"
)


_logger = logging.getLogger("oktimas.agentskills")


def is_agentskills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTSKILLS_AVAILABLE


def agentskills_memory_add(text: str, namespace: str = "agentskills") -> str:
    """Store a note in the OKTIMAS memory layer under the agentskills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentskills_memory_search(query: str, namespace: str = "agentskills", k: int = 3) -> list:
    """Search OKTIMAS memory for agentskills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentskills_get_info() -> dict:
    """Return agentskills integration info for discovery/registry."""
    return {
        "name": "agentskills",
        "repo": "https://github.com/agentskills/agentskills",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTSKILLS_AVAILABLE,
        "load_error": _AGENTSKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentskills_available",
            "agentskills_memory_add",
            "agentskills_memory_search",
        ],
    }


__all__ = [
    "is_agentskills_available",
    "agentskills_memory_add",
    "agentskills_memory_search",
    "agentskills_get_info",
]

if _AGENTSKILLS_AVAILABLE:
    _logger.info("agentskills adapter configured")
else:
    _logger.debug("agentskills adapter not configured")
