"""best-of-ml-python integration for OKTIMAS.

best-of-ml-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lukasmasuch/best-of-ml-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BEST_OF_ML_PYTHON_URL',)
_BEST_OF_ML_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BEST_OF_ML_PYTHON_ENDPOINT = _val
        break
_BEST_OF_ML_PYTHON_AVAILABLE = bool(_BEST_OF_ML_PYTHON_ENDPOINT)
_BEST_OF_ML_PYTHON_IMPORT_ERROR = None if _BEST_OF_ML_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the best-of-ml-python adapter"
)


_logger = logging.getLogger("oktimas.best_of_ml_python")


def is_best_of_ml_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BEST_OF_ML_PYTHON_AVAILABLE


def best_of_ml_python_memory_add(text: str, namespace: str = "best_of_ml_python") -> str:
    """Store a note in the OKTIMAS memory layer under the best-of-ml-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def best_of_ml_python_memory_search(query: str, namespace: str = "best_of_ml_python", k: int = 3) -> list:
    """Search OKTIMAS memory for best-of-ml-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def best_of_ml_python_get_info() -> dict:
    """Return best-of-ml-python integration info for discovery/registry."""
    return {
        "name": "best-of-ml-python",
        "repo": "https://github.com/lukasmasuch/best-of-ml-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _BEST_OF_ML_PYTHON_AVAILABLE,
        "load_error": _BEST_OF_ML_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_best_of_ml_python_available",
            "best_of_ml_python_memory_add",
            "best_of_ml_python_memory_search",
        ],
    }


__all__ = [
    "is_best_of_ml_python_available",
    "best_of_ml_python_memory_add",
    "best_of_ml_python_memory_search",
    "best_of_ml_python_get_info",
]

if _BEST_OF_ML_PYTHON_AVAILABLE:
    _logger.info("best-of-ml-python adapter configured")
else:
    _logger.debug("best-of-ml-python adapter not configured")
