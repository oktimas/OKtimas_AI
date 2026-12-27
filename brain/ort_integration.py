"""ort integration for OKTIMAS.

ort (Apache-2.0) [113] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pykeio/ort

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORT_URL',)
_ORT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORT_ENDPOINT = _val
        break
_ORT_AVAILABLE = bool(_ORT_ENDPOINT)
_ORT_IMPORT_ERROR = None if _ORT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ort adapter"
)


_logger = logging.getLogger("oktimas.ort")


def is_ort_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORT_AVAILABLE


def ort_memory_add(text: str, namespace: str = "ort") -> str:
    """Store a note in the OKTIMAS memory layer under the ort namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ort_memory_search(query: str, namespace: str = "ort", k: int = 3) -> list:
    """Search OKTIMAS memory for ort notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ort_get_info() -> dict:
    """Return ort integration info for discovery/registry."""
    return {
        "name": "ort",
        "repo": "https://github.com/pykeio/ort",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ORT_AVAILABLE,
        "load_error": _ORT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ort_available",
            "ort_memory_add",
            "ort_memory_search",
        ],
    }


__all__ = [
    "is_ort_available",
    "ort_memory_add",
    "ort_memory_search",
    "ort_get_info",
]

if _ORT_AVAILABLE:
    _logger.info("ort adapter configured")
else:
    _logger.debug("ort adapter not configured")
