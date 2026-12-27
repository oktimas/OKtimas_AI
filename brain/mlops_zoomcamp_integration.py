"""mlops-zoomcamp integration for OKTIMAS.

mlops-zoomcamp (unverified) [1376] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DataTalksClub/mlops-zoomcamp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MLOPS_ZOOMCAMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLOPS_ZOOMCAMP_ENDPOINT = _val
        break
_MLOPS_ZOOMCAMP_AVAILABLE = bool(_MLOPS_ZOOMCAMP_ENDPOINT)
_MLOPS_ZOOMCAMP_IMPORT_ERROR = None if _MLOPS_ZOOMCAMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlops-zoomcamp adapter"
)


_logger = logging.getLogger("oktimas.mlops_zoomcamp")


def is_mlops_zoomcamp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLOPS_ZOOMCAMP_AVAILABLE


def mlops_zoomcamp_memory_add(text: str, namespace: str = "mlops_zoomcamp") -> str:
    """Store a note in the OKTIMAS memory layer under the mlops-zoomcamp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlops_zoomcamp_memory_search(query: str, namespace: str = "mlops_zoomcamp", k: int = 3) -> list:
    """Search OKTIMAS memory for mlops-zoomcamp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlops_zoomcamp_get_info() -> dict:
    """Return mlops-zoomcamp integration info for discovery/registry."""
    return {
        "name": "mlops-zoomcamp",
        "repo": "https://github.com/DataTalksClub/mlops-zoomcamp",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLOPS_ZOOMCAMP_AVAILABLE,
        "load_error": _MLOPS_ZOOMCAMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlops_zoomcamp_available",
            "mlops_zoomcamp_memory_add",
            "mlops_zoomcamp_memory_search",
        ],
    }


__all__ = [
    "is_mlops_zoomcamp_available",
    "mlops_zoomcamp_memory_add",
    "mlops_zoomcamp_memory_search",
    "mlops_zoomcamp_get_info",
]

if _MLOPS_ZOOMCAMP_AVAILABLE:
    _logger.info("mlops-zoomcamp adapter configured")
else:
    _logger.debug("mlops-zoomcamp adapter not configured")
