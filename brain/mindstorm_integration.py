"""NLSOM integration for OKTIMAS.

NLSOM (MIT) [50] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metauto-ai/Mindstorm

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINDSTORM_URL',)
_MINDSTORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINDSTORM_ENDPOINT = _val
        break
_MINDSTORM_AVAILABLE = bool(_MINDSTORM_ENDPOINT)
_MINDSTORM_IMPORT_ERROR = None if _MINDSTORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NLSOM adapter"
)


_logger = logging.getLogger("oktimas.mindstorm")


def is_mindstorm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINDSTORM_AVAILABLE


def mindstorm_memory_add(text: str, namespace: str = "mindstorm") -> str:
    """Store a note in the OKTIMAS memory layer under the NLSOM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mindstorm_memory_search(query: str, namespace: str = "mindstorm", k: int = 3) -> list:
    """Search OKTIMAS memory for NLSOM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mindstorm_get_info() -> dict:
    """Return NLSOM integration info for discovery/registry."""
    return {
        "name": "NLSOM",
        "repo": "https://github.com/metauto-ai/Mindstorm",
        "license": "MIT",
        "kind": "adapter",
        "available": _MINDSTORM_AVAILABLE,
        "load_error": _MINDSTORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mindstorm_available",
            "mindstorm_memory_add",
            "mindstorm_memory_search",
        ],
    }


__all__ = [
    "is_mindstorm_available",
    "mindstorm_memory_add",
    "mindstorm_memory_search",
    "mindstorm_get_info",
]

if _MINDSTORM_AVAILABLE:
    _logger.info("NLSOM adapter configured")
else:
    _logger.debug("NLSOM adapter not configured")
