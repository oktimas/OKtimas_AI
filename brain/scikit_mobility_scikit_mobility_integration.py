"""scikit-mobility/scikit-mobility integration for OKTIMAS.

scikit-mobility/scikit-mobility (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scikit-mobility/scikit-mobility

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCIKIT_MOBILITY_SCIKIT_MOBILITY_URL',)
_SCIKIT_MOBILITY_SCIKIT_MOBILITY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCIKIT_MOBILITY_SCIKIT_MOBILITY_ENDPOINT = _val
        break
_SCIKIT_MOBILITY_SCIKIT_MOBILITY_AVAILABLE = bool(_SCIKIT_MOBILITY_SCIKIT_MOBILITY_ENDPOINT)
_SCIKIT_MOBILITY_SCIKIT_MOBILITY_IMPORT_ERROR = None if _SCIKIT_MOBILITY_SCIKIT_MOBILITY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scikit-mobility/scikit-mobility adapter"
)


_logger = logging.getLogger("oktimas.scikit_mobility_scikit_mobility")


def is_scikit_mobility_scikit_mobility_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCIKIT_MOBILITY_SCIKIT_MOBILITY_AVAILABLE


def scikit_mobility_scikit_mobility_memory_add(text: str, namespace: str = "scikit_mobility_scikit_mobility") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-mobility/scikit-mobility namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_mobility_scikit_mobility_memory_search(query: str, namespace: str = "scikit_mobility_scikit_mobility", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-mobility/scikit-mobility notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_mobility_scikit_mobility_get_info() -> dict:
    """Return scikit-mobility/scikit-mobility integration info for discovery/registry."""
    return {
        "name": "scikit-mobility/scikit-mobility",
        "repo": "https://github.com/scikit-mobility/scikit-mobility",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCIKIT_MOBILITY_SCIKIT_MOBILITY_AVAILABLE,
        "load_error": _SCIKIT_MOBILITY_SCIKIT_MOBILITY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scikit_mobility_scikit_mobility_available",
            "scikit_mobility_scikit_mobility_memory_add",
            "scikit_mobility_scikit_mobility_memory_search",
        ],
    }


__all__ = [
    "is_scikit_mobility_scikit_mobility_available",
    "scikit_mobility_scikit_mobility_memory_add",
    "scikit_mobility_scikit_mobility_memory_search",
    "scikit_mobility_scikit_mobility_get_info",
]

if _SCIKIT_MOBILITY_SCIKIT_MOBILITY_AVAILABLE:
    _logger.info("scikit-mobility/scikit-mobility adapter configured")
else:
    _logger.debug("scikit-mobility/scikit-mobility adapter not configured")
