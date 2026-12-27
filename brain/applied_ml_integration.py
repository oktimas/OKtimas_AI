"""applied-ml integration for OKTIMAS.

applied-ml (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eugeneyan/applied-ml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPLIED_ML_URL',)
_APPLIED_ML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPLIED_ML_ENDPOINT = _val
        break
_APPLIED_ML_AVAILABLE = bool(_APPLIED_ML_ENDPOINT)
_APPLIED_ML_IMPORT_ERROR = None if _APPLIED_ML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the applied-ml adapter"
)


_logger = logging.getLogger("oktimas.applied_ml")


def is_applied_ml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPLIED_ML_AVAILABLE


def applied_ml_memory_add(text: str, namespace: str = "applied_ml") -> str:
    """Store a note in the OKTIMAS memory layer under the applied-ml namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def applied_ml_memory_search(query: str, namespace: str = "applied_ml", k: int = 3) -> list:
    """Search OKTIMAS memory for applied-ml notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def applied_ml_get_info() -> dict:
    """Return applied-ml integration info for discovery/registry."""
    return {
        "name": "applied-ml",
        "repo": "https://github.com/eugeneyan/applied-ml",
        "license": "unverified",
        "kind": "adapter",
        "available": _APPLIED_ML_AVAILABLE,
        "load_error": _APPLIED_ML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_applied_ml_available",
            "applied_ml_memory_add",
            "applied_ml_memory_search",
        ],
    }


__all__ = [
    "is_applied_ml_available",
    "applied_ml_memory_add",
    "applied_ml_memory_search",
    "applied_ml_get_info",
]

if _APPLIED_ML_AVAILABLE:
    _logger.info("applied-ml adapter configured")
else:
    _logger.debug("applied-ml adapter not configured")
