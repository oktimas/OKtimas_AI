"""handson-ml integration for OKTIMAS.

handson-ml (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ageron/handson-ml

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HANDSON_ML_URL',)
_HANDSON_ML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HANDSON_ML_ENDPOINT = _val
        break
_HANDSON_ML_AVAILABLE = bool(_HANDSON_ML_ENDPOINT)
_HANDSON_ML_IMPORT_ERROR = None if _HANDSON_ML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the handson-ml adapter"
)


_logger = logging.getLogger("oktimas.handson_ml")


def is_handson_ml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HANDSON_ML_AVAILABLE


def handson_ml_memory_add(text: str, namespace: str = "handson_ml") -> str:
    """Store a note in the OKTIMAS memory layer under the handson-ml namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def handson_ml_memory_search(query: str, namespace: str = "handson_ml", k: int = 3) -> list:
    """Search OKTIMAS memory for handson-ml notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def handson_ml_get_info() -> dict:
    """Return handson-ml integration info for discovery/registry."""
    return {
        "name": "handson-ml",
        "repo": "https://github.com/ageron/handson-ml",
        "license": "unverified",
        "kind": "adapter",
        "available": _HANDSON_ML_AVAILABLE,
        "load_error": _HANDSON_ML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_handson_ml_available",
            "handson_ml_memory_add",
            "handson_ml_memory_search",
        ],
    }


__all__ = [
    "is_handson_ml_available",
    "handson_ml_memory_add",
    "handson_ml_memory_search",
    "handson_ml_get_info",
]

if _HANDSON_ML_AVAILABLE:
    _logger.info("handson-ml adapter configured")
else:
    _logger.debug("handson-ml adapter not configured")
