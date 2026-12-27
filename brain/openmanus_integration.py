"""OpenManus integration for OKTIMAS.

OpenManus (MIT) [B63] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FoundationAgents/OpenManus

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMANUS_DIR',)
_OPENMANUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMANUS_ENDPOINT = _val
        break
_OPENMANUS_AVAILABLE = bool(_OPENMANUS_ENDPOINT)
_OPENMANUS_IMPORT_ERROR = None if _OPENMANUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenManus adapter"
)


_logger = logging.getLogger("oktimas.openmanus")


def is_openmanus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMANUS_AVAILABLE


def openmanus_memory_add(text: str, namespace: str = "openmanus") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenManus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmanus_memory_search(query: str, namespace: str = "openmanus", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenManus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmanus_get_info() -> dict:
    """Return OpenManus integration info for discovery/registry."""
    return {
        "name": "OpenManus",
        "repo": "https://github.com/FoundationAgents/OpenManus",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENMANUS_AVAILABLE,
        "load_error": _OPENMANUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmanus_available",
            "openmanus_memory_add",
            "openmanus_memory_search",
        ],
    }


__all__ = [
    "is_openmanus_available",
    "openmanus_memory_add",
    "openmanus_memory_search",
    "openmanus_get_info",
]

if _OPENMANUS_AVAILABLE:
    _logger.info("OpenManus adapter configured")
else:
    _logger.debug("OpenManus adapter not configured")
