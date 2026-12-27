"""OmniGibson integration for OKTIMAS.

OmniGibson (unverified) [533] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/StanfordVL/BEHAVIOR-1K

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMNIGIBSON_URL',)
_OMNIGIBSON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIGIBSON_ENDPOINT = _val
        break
_OMNIGIBSON_AVAILABLE = bool(_OMNIGIBSON_ENDPOINT)
_OMNIGIBSON_IMPORT_ERROR = None if _OMNIGIBSON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OmniGibson adapter"
)


_logger = logging.getLogger("oktimas.omnigibson")


def is_omnigibson_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIGIBSON_AVAILABLE


def omnigibson_memory_add(text: str, namespace: str = "omnigibson") -> str:
    """Store a note in the OKTIMAS memory layer under the OmniGibson namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omnigibson_memory_search(query: str, namespace: str = "omnigibson", k: int = 3) -> list:
    """Search OKTIMAS memory for OmniGibson notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omnigibson_get_info() -> dict:
    """Return OmniGibson integration info for discovery/registry."""
    return {
        "name": "OmniGibson",
        "repo": "https://github.com/StanfordVL/BEHAVIOR-1K",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMNIGIBSON_AVAILABLE,
        "load_error": _OMNIGIBSON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omnigibson_available",
            "omnigibson_memory_add",
            "omnigibson_memory_search",
        ],
    }


__all__ = [
    "is_omnigibson_available",
    "omnigibson_memory_add",
    "omnigibson_memory_search",
    "omnigibson_get_info",
]

if _OMNIGIBSON_AVAILABLE:
    _logger.info("OmniGibson adapter configured")
else:
    _logger.debug("OmniGibson adapter not configured")
