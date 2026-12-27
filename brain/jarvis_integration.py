"""JARVIS integration for OKTIMAS.

JARVIS (MIT) [B10] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/JARVIS

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JARVIS_DIR',)
_JARVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JARVIS_ENDPOINT = _val
        break
_JARVIS_AVAILABLE = bool(_JARVIS_ENDPOINT)
_JARVIS_IMPORT_ERROR = None if _JARVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JARVIS adapter"
)


_logger = logging.getLogger("oktimas.jarvis")


def is_jarvis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JARVIS_AVAILABLE


def jarvis_memory_add(text: str, namespace: str = "jarvis") -> str:
    """Store a note in the OKTIMAS memory layer under the JARVIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jarvis_memory_search(query: str, namespace: str = "jarvis", k: int = 3) -> list:
    """Search OKTIMAS memory for JARVIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jarvis_get_info() -> dict:
    """Return JARVIS integration info for discovery/registry."""
    return {
        "name": "JARVIS",
        "repo": "https://github.com/microsoft/JARVIS",
        "license": "MIT",
        "kind": "adapter",
        "available": _JARVIS_AVAILABLE,
        "load_error": _JARVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jarvis_available",
            "jarvis_memory_add",
            "jarvis_memory_search",
        ],
    }


__all__ = [
    "is_jarvis_available",
    "jarvis_memory_add",
    "jarvis_memory_search",
    "jarvis_get_info",
]

if _JARVIS_AVAILABLE:
    _logger.info("JARVIS adapter configured")
else:
    _logger.debug("JARVIS adapter not configured")
