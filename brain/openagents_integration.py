"""OpenAgents integration for OKTIMAS.

OpenAgents (Apache-2.0) [B11] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xlang-ai/OpenAgents

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAGENTS_DIR',)
_OPENAGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAGENTS_ENDPOINT = _val
        break
_OPENAGENTS_AVAILABLE = bool(_OPENAGENTS_ENDPOINT)
_OPENAGENTS_IMPORT_ERROR = None if _OPENAGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAgents adapter"
)


_logger = logging.getLogger("oktimas.openagents")


def is_openagents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAGENTS_AVAILABLE


def openagents_memory_add(text: str, namespace: str = "openagents") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAgents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openagents_memory_search(query: str, namespace: str = "openagents", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAgents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openagents_get_info() -> dict:
    """Return OpenAgents integration info for discovery/registry."""
    return {
        "name": "OpenAgents",
        "repo": "https://github.com/xlang-ai/OpenAgents",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENAGENTS_AVAILABLE,
        "load_error": _OPENAGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openagents_available",
            "openagents_memory_add",
            "openagents_memory_search",
        ],
    }


__all__ = [
    "is_openagents_available",
    "openagents_memory_add",
    "openagents_memory_search",
    "openagents_get_info",
]

if _OPENAGENTS_AVAILABLE:
    _logger.info("OpenAgents adapter configured")
else:
    _logger.debug("OpenAgents adapter not configured")
