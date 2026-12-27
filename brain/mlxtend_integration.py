"""mlxtend integration for OKTIMAS.

mlxtend (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rasbt/mlxtend

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLXTEND_URL',)
_MLXTEND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLXTEND_ENDPOINT = _val
        break
_MLXTEND_AVAILABLE = bool(_MLXTEND_ENDPOINT)
_MLXTEND_IMPORT_ERROR = None if _MLXTEND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mlxtend adapter"
)


_logger = logging.getLogger("oktimas.mlxtend")


def is_mlxtend_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLXTEND_AVAILABLE


def mlxtend_memory_add(text: str, namespace: str = "mlxtend") -> str:
    """Store a note in the OKTIMAS memory layer under the mlxtend namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mlxtend_memory_search(query: str, namespace: str = "mlxtend", k: int = 3) -> list:
    """Search OKTIMAS memory for mlxtend notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mlxtend_get_info() -> dict:
    """Return mlxtend integration info for discovery/registry."""
    return {
        "name": "mlxtend",
        "repo": "https://github.com/rasbt/mlxtend",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLXTEND_AVAILABLE,
        "load_error": _MLXTEND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mlxtend_available",
            "mlxtend_memory_add",
            "mlxtend_memory_search",
        ],
    }


__all__ = [
    "is_mlxtend_available",
    "mlxtend_memory_add",
    "mlxtend_memory_search",
    "mlxtend_get_info",
]

if _MLXTEND_AVAILABLE:
    _logger.info("mlxtend adapter configured")
else:
    _logger.debug("mlxtend adapter not configured")
