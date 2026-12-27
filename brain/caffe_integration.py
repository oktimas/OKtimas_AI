"""caffe integration for OKTIMAS.

caffe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BVLC/caffe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAFFE_URL',)
_CAFFE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAFFE_ENDPOINT = _val
        break
_CAFFE_AVAILABLE = bool(_CAFFE_ENDPOINT)
_CAFFE_IMPORT_ERROR = None if _CAFFE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the caffe adapter"
)


_logger = logging.getLogger("oktimas.caffe")


def is_caffe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAFFE_AVAILABLE


def caffe_memory_add(text: str, namespace: str = "caffe") -> str:
    """Store a note in the OKTIMAS memory layer under the caffe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def caffe_memory_search(query: str, namespace: str = "caffe", k: int = 3) -> list:
    """Search OKTIMAS memory for caffe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def caffe_get_info() -> dict:
    """Return caffe integration info for discovery/registry."""
    return {
        "name": "caffe",
        "repo": "https://github.com/BVLC/caffe",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAFFE_AVAILABLE,
        "load_error": _CAFFE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_caffe_available",
            "caffe_memory_add",
            "caffe_memory_search",
        ],
    }


__all__ = [
    "is_caffe_available",
    "caffe_memory_add",
    "caffe_memory_search",
    "caffe_get_info",
]

if _CAFFE_AVAILABLE:
    _logger.info("caffe adapter configured")
else:
    _logger.debug("caffe adapter not configured")
