"""ragflow integration for OKTIMAS.

ragflow (Apache-2.0) [66] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/infiniflow/ragflow

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RAGFLOW_I2_URL',)
_RAGFLOW_I2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RAGFLOW_I2_ENDPOINT = _val
        break
_RAGFLOW_I2_AVAILABLE = bool(_RAGFLOW_I2_ENDPOINT)
_RAGFLOW_I2_IMPORT_ERROR = None if _RAGFLOW_I2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ragflow adapter"
)


_logger = logging.getLogger("oktimas.ragflow_i2")


def is_ragflow_i2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RAGFLOW_I2_AVAILABLE


def ragflow_i2_memory_add(text: str, namespace: str = "ragflow_i2") -> str:
    """Store a note in the OKTIMAS memory layer under the ragflow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ragflow_i2_memory_search(query: str, namespace: str = "ragflow_i2", k: int = 3) -> list:
    """Search OKTIMAS memory for ragflow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ragflow_i2_get_info() -> dict:
    """Return ragflow integration info for discovery/registry."""
    return {
        "name": "ragflow",
        "repo": "https://github.com/infiniflow/ragflow",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RAGFLOW_I2_AVAILABLE,
        "load_error": _RAGFLOW_I2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ragflow_i2_available",
            "ragflow_i2_memory_add",
            "ragflow_i2_memory_search",
        ],
    }


__all__ = [
    "is_ragflow_i2_available",
    "ragflow_i2_memory_add",
    "ragflow_i2_memory_search",
    "ragflow_i2_get_info",
]

if _RAGFLOW_I2_AVAILABLE:
    _logger.info("ragflow adapter configured")
else:
    _logger.debug("ragflow adapter not configured")
