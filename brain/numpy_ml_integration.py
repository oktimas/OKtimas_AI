"""numpy-ml integration for OKTIMAS.

numpy-ml (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ddbourgin/numpy-ml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUMPY_ML_URL',)
_NUMPY_ML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUMPY_ML_ENDPOINT = _val
        break
_NUMPY_ML_AVAILABLE = bool(_NUMPY_ML_ENDPOINT)
_NUMPY_ML_IMPORT_ERROR = None if _NUMPY_ML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the numpy-ml adapter"
)


_logger = logging.getLogger("oktimas.numpy_ml")


def is_numpy_ml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUMPY_ML_AVAILABLE


def numpy_ml_memory_add(text: str, namespace: str = "numpy_ml") -> str:
    """Store a note in the OKTIMAS memory layer under the numpy-ml namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def numpy_ml_memory_search(query: str, namespace: str = "numpy_ml", k: int = 3) -> list:
    """Search OKTIMAS memory for numpy-ml notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def numpy_ml_get_info() -> dict:
    """Return numpy-ml integration info for discovery/registry."""
    return {
        "name": "numpy-ml",
        "repo": "https://github.com/ddbourgin/numpy-ml",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUMPY_ML_AVAILABLE,
        "load_error": _NUMPY_ML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_numpy_ml_available",
            "numpy_ml_memory_add",
            "numpy_ml_memory_search",
        ],
    }


__all__ = [
    "is_numpy_ml_available",
    "numpy_ml_memory_add",
    "numpy_ml_memory_search",
    "numpy_ml_get_info",
]

if _NUMPY_ML_AVAILABLE:
    _logger.info("numpy-ml adapter configured")
else:
    _logger.debug("numpy-ml adapter not configured")
