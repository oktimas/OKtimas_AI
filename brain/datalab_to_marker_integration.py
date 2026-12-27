"""marker integration for OKTIMAS.

marker (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datalab-to/marker

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATALAB_TO_MARKER_URL',)
_DATALAB_TO_MARKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATALAB_TO_MARKER_ENDPOINT = _val
        break
_DATALAB_TO_MARKER_AVAILABLE = bool(_DATALAB_TO_MARKER_ENDPOINT)
_DATALAB_TO_MARKER_IMPORT_ERROR = None if _DATALAB_TO_MARKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the marker adapter"
)


_logger = logging.getLogger("oktimas.datalab_to_marker")


def is_datalab_to_marker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATALAB_TO_MARKER_AVAILABLE


def datalab_to_marker_memory_add(text: str, namespace: str = "datalab_to_marker") -> str:
    """Store a note in the OKTIMAS memory layer under the marker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datalab_to_marker_memory_search(query: str, namespace: str = "datalab_to_marker", k: int = 3) -> list:
    """Search OKTIMAS memory for marker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datalab_to_marker_get_info() -> dict:
    """Return marker integration info for discovery/registry."""
    return {
        "name": "marker",
        "repo": "https://github.com/datalab-to/marker",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DATALAB_TO_MARKER_AVAILABLE,
        "load_error": _DATALAB_TO_MARKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_datalab_to_marker_available",
            "datalab_to_marker_memory_add",
            "datalab_to_marker_memory_search",
        ],
    }


__all__ = [
    "is_datalab_to_marker_available",
    "datalab_to_marker_memory_add",
    "datalab_to_marker_memory_search",
    "datalab_to_marker_get_info",
]

if _DATALAB_TO_MARKER_AVAILABLE:
    _logger.info("marker adapter configured")
else:
    _logger.debug("marker adapter not configured")
