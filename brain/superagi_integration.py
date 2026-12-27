"""SuperAGI integration for OKTIMAS.

SuperAGI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/transformeroptimus/superagi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERAGI_URL',)
_SUPERAGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERAGI_ENDPOINT = _val
        break
_SUPERAGI_AVAILABLE = bool(_SUPERAGI_ENDPOINT)
_SUPERAGI_IMPORT_ERROR = None if _SUPERAGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SuperAGI adapter"
)


_logger = logging.getLogger("oktimas.superagi")


def is_superagi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERAGI_AVAILABLE


def superagi_memory_add(text: str, namespace: str = "superagi") -> str:
    """Store a note in the OKTIMAS memory layer under the SuperAGI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superagi_memory_search(query: str, namespace: str = "superagi", k: int = 3) -> list:
    """Search OKTIMAS memory for SuperAGI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superagi_get_info() -> dict:
    """Return SuperAGI integration info for discovery/registry."""
    return {
        "name": "SuperAGI",
        "repo": "https://github.com/transformeroptimus/superagi",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUPERAGI_AVAILABLE,
        "load_error": _SUPERAGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superagi_available",
            "superagi_memory_add",
            "superagi_memory_search",
        ],
    }


__all__ = [
    "is_superagi_available",
    "superagi_memory_add",
    "superagi_memory_search",
    "superagi_get_info",
]

if _SUPERAGI_AVAILABLE:
    _logger.info("SuperAGI adapter configured")
else:
    _logger.debug("SuperAGI adapter not configured")
