"""ml-visuals integration for OKTIMAS.

ml-visuals (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dair-ai/ml-visuals

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_VISUALS_URL',)
_ML_VISUALS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_VISUALS_ENDPOINT = _val
        break
_ML_VISUALS_AVAILABLE = bool(_ML_VISUALS_ENDPOINT)
_ML_VISUALS_IMPORT_ERROR = None if _ML_VISUALS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ml-visuals adapter"
)


_logger = logging.getLogger("oktimas.ml_visuals")


def is_ml_visuals_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_VISUALS_AVAILABLE


def ml_visuals_memory_add(text: str, namespace: str = "ml_visuals") -> str:
    """Store a note in the OKTIMAS memory layer under the ml-visuals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_visuals_memory_search(query: str, namespace: str = "ml_visuals", k: int = 3) -> list:
    """Search OKTIMAS memory for ml-visuals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_visuals_get_info() -> dict:
    """Return ml-visuals integration info for discovery/registry."""
    return {
        "name": "ml-visuals",
        "repo": "https://github.com/dair-ai/ml-visuals",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_VISUALS_AVAILABLE,
        "load_error": _ML_VISUALS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_visuals_available",
            "ml_visuals_memory_add",
            "ml_visuals_memory_search",
        ],
    }


__all__ = [
    "is_ml_visuals_available",
    "ml_visuals_memory_add",
    "ml_visuals_memory_search",
    "ml_visuals_get_info",
]

if _ML_VISUALS_AVAILABLE:
    _logger.info("ml-visuals adapter configured")
else:
    _logger.debug("ml-visuals adapter not configured")
