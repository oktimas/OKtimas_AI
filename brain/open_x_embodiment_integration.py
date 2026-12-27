"""Open X-Embodiment integration for OKTIMAS.

Open X-Embodiment (unverified) [514] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-deepmind/open_x_embodiment

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_X_EMBODIMENT_URL',)
_OPEN_X_EMBODIMENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_X_EMBODIMENT_ENDPOINT = _val
        break
_OPEN_X_EMBODIMENT_AVAILABLE = bool(_OPEN_X_EMBODIMENT_ENDPOINT)
_OPEN_X_EMBODIMENT_IMPORT_ERROR = None if _OPEN_X_EMBODIMENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open X-Embodiment adapter"
)


_logger = logging.getLogger("oktimas.open_x_embodiment")


def is_open_x_embodiment_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_X_EMBODIMENT_AVAILABLE


def open_x_embodiment_memory_add(text: str, namespace: str = "open_x_embodiment") -> str:
    """Store a note in the OKTIMAS memory layer under the Open X-Embodiment namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_x_embodiment_memory_search(query: str, namespace: str = "open_x_embodiment", k: int = 3) -> list:
    """Search OKTIMAS memory for Open X-Embodiment notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_x_embodiment_get_info() -> dict:
    """Return Open X-Embodiment integration info for discovery/registry."""
    return {
        "name": "Open X-Embodiment",
        "repo": "https://github.com/google-deepmind/open_x_embodiment",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_X_EMBODIMENT_AVAILABLE,
        "load_error": _OPEN_X_EMBODIMENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_x_embodiment_available",
            "open_x_embodiment_memory_add",
            "open_x_embodiment_memory_search",
        ],
    }


__all__ = [
    "is_open_x_embodiment_available",
    "open_x_embodiment_memory_add",
    "open_x_embodiment_memory_search",
    "open_x_embodiment_get_info",
]

if _OPEN_X_EMBODIMENT_AVAILABLE:
    _logger.info("Open X-Embodiment adapter configured")
else:
    _logger.debug("Open X-Embodiment adapter not configured")
