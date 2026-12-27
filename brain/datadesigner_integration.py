"""DataDesigner integration for OKTIMAS.

DataDesigner (Apache-2.0) [118] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-NeMo/DataDesigner

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATADESIGNER_URL',)
_DATADESIGNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATADESIGNER_ENDPOINT = _val
        break
_DATADESIGNER_AVAILABLE = bool(_DATADESIGNER_ENDPOINT)
_DATADESIGNER_IMPORT_ERROR = None if _DATADESIGNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DataDesigner adapter"
)


_logger = logging.getLogger("oktimas.datadesigner")


def is_datadesigner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATADESIGNER_AVAILABLE


def datadesigner_memory_add(text: str, namespace: str = "datadesigner") -> str:
    """Store a note in the OKTIMAS memory layer under the DataDesigner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datadesigner_memory_search(query: str, namespace: str = "datadesigner", k: int = 3) -> list:
    """Search OKTIMAS memory for DataDesigner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datadesigner_get_info() -> dict:
    """Return DataDesigner integration info for discovery/registry."""
    return {
        "name": "DataDesigner",
        "repo": "https://github.com/NVIDIA-NeMo/DataDesigner",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DATADESIGNER_AVAILABLE,
        "load_error": _DATADESIGNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_datadesigner_available",
            "datadesigner_memory_add",
            "datadesigner_memory_search",
        ],
    }


__all__ = [
    "is_datadesigner_available",
    "datadesigner_memory_add",
    "datadesigner_memory_search",
    "datadesigner_get_info",
]

if _DATADESIGNER_AVAILABLE:
    _logger.info("DataDesigner adapter configured")
else:
    _logger.debug("DataDesigner adapter not configured")
