"""ML-From-Scratch integration for OKTIMAS.

ML-From-Scratch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eriklindernoren/ML-From-Scratch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_FROM_SCRATCH_URL',)
_ML_FROM_SCRATCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_FROM_SCRATCH_ENDPOINT = _val
        break
_ML_FROM_SCRATCH_AVAILABLE = bool(_ML_FROM_SCRATCH_ENDPOINT)
_ML_FROM_SCRATCH_IMPORT_ERROR = None if _ML_FROM_SCRATCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ML-From-Scratch adapter"
)


_logger = logging.getLogger("oktimas.ml_from_scratch")


def is_ml_from_scratch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_FROM_SCRATCH_AVAILABLE


def ml_from_scratch_memory_add(text: str, namespace: str = "ml_from_scratch") -> str:
    """Store a note in the OKTIMAS memory layer under the ML-From-Scratch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_from_scratch_memory_search(query: str, namespace: str = "ml_from_scratch", k: int = 3) -> list:
    """Search OKTIMAS memory for ML-From-Scratch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_from_scratch_get_info() -> dict:
    """Return ML-From-Scratch integration info for discovery/registry."""
    return {
        "name": "ML-From-Scratch",
        "repo": "https://github.com/eriklindernoren/ML-From-Scratch",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_FROM_SCRATCH_AVAILABLE,
        "load_error": _ML_FROM_SCRATCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_from_scratch_available",
            "ml_from_scratch_memory_add",
            "ml_from_scratch_memory_search",
        ],
    }


__all__ = [
    "is_ml_from_scratch_available",
    "ml_from_scratch_memory_add",
    "ml_from_scratch_memory_search",
    "ml_from_scratch_get_info",
]

if _ML_FROM_SCRATCH_AVAILABLE:
    _logger.info("ML-From-Scratch adapter configured")
else:
    _logger.debug("ML-From-Scratch adapter not configured")
