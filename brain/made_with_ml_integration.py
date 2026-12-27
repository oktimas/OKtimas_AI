"""Made-With-ML integration for OKTIMAS.

Made-With-ML (unverified) [1375] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GokuMohandas/Made-With-ML

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MADE_WITH_ML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MADE_WITH_ML_ENDPOINT = _val
        break
_MADE_WITH_ML_AVAILABLE = bool(_MADE_WITH_ML_ENDPOINT)
_MADE_WITH_ML_IMPORT_ERROR = None if _MADE_WITH_ML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Made-With-ML adapter"
)


_logger = logging.getLogger("oktimas.made_with_ml")


def is_made_with_ml_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MADE_WITH_ML_AVAILABLE


def made_with_ml_memory_add(text: str, namespace: str = "made_with_ml") -> str:
    """Store a note in the OKTIMAS memory layer under the Made-With-ML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def made_with_ml_memory_search(query: str, namespace: str = "made_with_ml", k: int = 3) -> list:
    """Search OKTIMAS memory for Made-With-ML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def made_with_ml_get_info() -> dict:
    """Return Made-With-ML integration info for discovery/registry."""
    return {
        "name": "Made-With-ML",
        "repo": "https://github.com/GokuMohandas/Made-With-ML",
        "license": "unverified",
        "kind": "adapter",
        "available": _MADE_WITH_ML_AVAILABLE,
        "load_error": _MADE_WITH_ML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_made_with_ml_available",
            "made_with_ml_memory_add",
            "made_with_ml_memory_search",
        ],
    }


__all__ = [
    "is_made_with_ml_available",
    "made_with_ml_memory_add",
    "made_with_ml_memory_search",
    "made_with_ml_get_info",
]

if _MADE_WITH_ML_AVAILABLE:
    _logger.info("Made-With-ML adapter configured")
else:
    _logger.debug("Made-With-ML adapter not configured")
