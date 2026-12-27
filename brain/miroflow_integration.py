"""MiroFlow integration for OKTIMAS.

MiroFlow (MIT) [B62] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MiroMindAI/MiroFlow

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIROFLOW_DIR',)
_MIROFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIROFLOW_ENDPOINT = _val
        break
_MIROFLOW_AVAILABLE = bool(_MIROFLOW_ENDPOINT)
_MIROFLOW_IMPORT_ERROR = None if _MIROFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MiroFlow adapter"
)


_logger = logging.getLogger("oktimas.miroflow")


def is_miroflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIROFLOW_AVAILABLE


def miroflow_memory_add(text: str, namespace: str = "miroflow") -> str:
    """Store a note in the OKTIMAS memory layer under the MiroFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def miroflow_memory_search(query: str, namespace: str = "miroflow", k: int = 3) -> list:
    """Search OKTIMAS memory for MiroFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def miroflow_get_info() -> dict:
    """Return MiroFlow integration info for discovery/registry."""
    return {
        "name": "MiroFlow",
        "repo": "https://github.com/MiroMindAI/MiroFlow",
        "license": "MIT",
        "kind": "adapter",
        "available": _MIROFLOW_AVAILABLE,
        "load_error": _MIROFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_miroflow_available",
            "miroflow_memory_add",
            "miroflow_memory_search",
        ],
    }


__all__ = [
    "is_miroflow_available",
    "miroflow_memory_add",
    "miroflow_memory_search",
    "miroflow_get_info",
]

if _MIROFLOW_AVAILABLE:
    _logger.info("MiroFlow adapter configured")
else:
    _logger.debug("MiroFlow adapter not configured")
