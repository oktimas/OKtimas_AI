"""machine-learning-zoomcamp integration for OKTIMAS.

machine-learning-zoomcamp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DataTalksClub/machine-learning-zoomcamp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MACHINE_LEARNING_ZOOMCAMP_URL',)
_MACHINE_LEARNING_ZOOMCAMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACHINE_LEARNING_ZOOMCAMP_ENDPOINT = _val
        break
_MACHINE_LEARNING_ZOOMCAMP_AVAILABLE = bool(_MACHINE_LEARNING_ZOOMCAMP_ENDPOINT)
_MACHINE_LEARNING_ZOOMCAMP_IMPORT_ERROR = None if _MACHINE_LEARNING_ZOOMCAMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the machine-learning-zoomcamp adapter"
)


_logger = logging.getLogger("oktimas.machine_learning_zoomcamp")


def is_machine_learning_zoomcamp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACHINE_LEARNING_ZOOMCAMP_AVAILABLE


def machine_learning_zoomcamp_memory_add(text: str, namespace: str = "machine_learning_zoomcamp") -> str:
    """Store a note in the OKTIMAS memory layer under the machine-learning-zoomcamp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def machine_learning_zoomcamp_memory_search(query: str, namespace: str = "machine_learning_zoomcamp", k: int = 3) -> list:
    """Search OKTIMAS memory for machine-learning-zoomcamp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def machine_learning_zoomcamp_get_info() -> dict:
    """Return machine-learning-zoomcamp integration info for discovery/registry."""
    return {
        "name": "machine-learning-zoomcamp",
        "repo": "https://github.com/DataTalksClub/machine-learning-zoomcamp",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACHINE_LEARNING_ZOOMCAMP_AVAILABLE,
        "load_error": _MACHINE_LEARNING_ZOOMCAMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_machine_learning_zoomcamp_available",
            "machine_learning_zoomcamp_memory_add",
            "machine_learning_zoomcamp_memory_search",
        ],
    }


__all__ = [
    "is_machine_learning_zoomcamp_available",
    "machine_learning_zoomcamp_memory_add",
    "machine_learning_zoomcamp_memory_search",
    "machine_learning_zoomcamp_get_info",
]

if _MACHINE_LEARNING_ZOOMCAMP_AVAILABLE:
    _logger.info("machine-learning-zoomcamp adapter configured")
else:
    _logger.debug("machine-learning-zoomcamp adapter not configured")
