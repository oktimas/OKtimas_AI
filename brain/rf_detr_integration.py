"""RF-DETR integration for OKTIMAS.

RF-DETR (unverified) [121] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/roboflow/rf-detr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RF_DETR_URL',)
_RF_DETR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RF_DETR_ENDPOINT = _val
        break
_RF_DETR_AVAILABLE = bool(_RF_DETR_ENDPOINT)
_RF_DETR_IMPORT_ERROR = None if _RF_DETR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RF-DETR adapter"
)


_logger = logging.getLogger("oktimas.rf_detr")


def is_rf_detr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RF_DETR_AVAILABLE


def rf_detr_memory_add(text: str, namespace: str = "rf_detr") -> str:
    """Store a note in the OKTIMAS memory layer under the RF-DETR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rf_detr_memory_search(query: str, namespace: str = "rf_detr", k: int = 3) -> list:
    """Search OKTIMAS memory for RF-DETR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rf_detr_get_info() -> dict:
    """Return RF-DETR integration info for discovery/registry."""
    return {
        "name": "RF-DETR",
        "repo": "https://github.com/roboflow/rf-detr",
        "license": "unverified",
        "kind": "adapter",
        "available": _RF_DETR_AVAILABLE,
        "load_error": _RF_DETR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rf_detr_available",
            "rf_detr_memory_add",
            "rf_detr_memory_search",
        ],
    }


__all__ = [
    "is_rf_detr_available",
    "rf_detr_memory_add",
    "rf_detr_memory_search",
    "rf_detr_get_info",
]

if _RF_DETR_AVAILABLE:
    _logger.info("RF-DETR adapter configured")
else:
    _logger.debug("RF-DETR adapter not configured")
