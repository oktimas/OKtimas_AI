"""LMFlow integration for OKTIMAS.

LMFlow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/optimalscale/lmflow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LMFLOW_URL',)
_LMFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LMFLOW_ENDPOINT = _val
        break
_LMFLOW_AVAILABLE = bool(_LMFLOW_ENDPOINT)
_LMFLOW_IMPORT_ERROR = None if _LMFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LMFlow adapter"
)


_logger = logging.getLogger("oktimas.lmflow")


def is_lmflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LMFLOW_AVAILABLE


def lmflow_memory_add(text: str, namespace: str = "lmflow") -> str:
    """Store a note in the OKTIMAS memory layer under the LMFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lmflow_memory_search(query: str, namespace: str = "lmflow", k: int = 3) -> list:
    """Search OKTIMAS memory for LMFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lmflow_get_info() -> dict:
    """Return LMFlow integration info for discovery/registry."""
    return {
        "name": "LMFlow",
        "repo": "https://github.com/optimalscale/lmflow",
        "license": "unverified",
        "kind": "adapter",
        "available": _LMFLOW_AVAILABLE,
        "load_error": _LMFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lmflow_available",
            "lmflow_memory_add",
            "lmflow_memory_search",
        ],
    }


__all__ = [
    "is_lmflow_available",
    "lmflow_memory_add",
    "lmflow_memory_search",
    "lmflow_get_info",
]

if _LMFLOW_AVAILABLE:
    _logger.info("LMFlow adapter configured")
else:
    _logger.debug("LMFlow adapter not configured")
