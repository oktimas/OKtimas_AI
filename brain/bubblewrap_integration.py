"""bubblewrap integration for OKTIMAS.

bubblewrap (unverified) [1477] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/containers/bubblewrap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BUBBLEWRAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUBBLEWRAP_ENDPOINT = _val
        break
_BUBBLEWRAP_AVAILABLE = bool(_BUBBLEWRAP_ENDPOINT)
_BUBBLEWRAP_IMPORT_ERROR = None if _BUBBLEWRAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bubblewrap adapter"
)


_logger = logging.getLogger("oktimas.bubblewrap")


def is_bubblewrap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUBBLEWRAP_AVAILABLE


def bubblewrap_memory_add(text: str, namespace: str = "bubblewrap") -> str:
    """Store a note in the OKTIMAS memory layer under the bubblewrap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bubblewrap_memory_search(query: str, namespace: str = "bubblewrap", k: int = 3) -> list:
    """Search OKTIMAS memory for bubblewrap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bubblewrap_get_info() -> dict:
    """Return bubblewrap integration info for discovery/registry."""
    return {
        "name": "bubblewrap",
        "repo": "https://github.com/containers/bubblewrap",
        "license": "unverified",
        "kind": "adapter",
        "available": _BUBBLEWRAP_AVAILABLE,
        "load_error": _BUBBLEWRAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bubblewrap_available",
            "bubblewrap_memory_add",
            "bubblewrap_memory_search",
        ],
    }


__all__ = [
    "is_bubblewrap_available",
    "bubblewrap_memory_add",
    "bubblewrap_memory_search",
    "bubblewrap_get_info",
]

if _BUBBLEWRAP_AVAILABLE:
    _logger.info("bubblewrap adapter configured")
else:
    _logger.debug("bubblewrap adapter not configured")
