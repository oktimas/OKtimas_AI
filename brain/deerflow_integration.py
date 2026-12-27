"""DeerFlow integration for OKTIMAS.

DeerFlow (MIT) [B57] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/deer-flow

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEERFLOW_DIR',)
_DEERFLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEERFLOW_ENDPOINT = _val
        break
_DEERFLOW_AVAILABLE = bool(_DEERFLOW_ENDPOINT)
_DEERFLOW_IMPORT_ERROR = None if _DEERFLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeerFlow adapter"
)


_logger = logging.getLogger("oktimas.deerflow")


def is_deerflow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEERFLOW_AVAILABLE


def deerflow_memory_add(text: str, namespace: str = "deerflow") -> str:
    """Store a note in the OKTIMAS memory layer under the DeerFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deerflow_memory_search(query: str, namespace: str = "deerflow", k: int = 3) -> list:
    """Search OKTIMAS memory for DeerFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deerflow_get_info() -> dict:
    """Return DeerFlow integration info for discovery/registry."""
    return {
        "name": "DeerFlow",
        "repo": "https://github.com/bytedance/deer-flow",
        "license": "MIT",
        "kind": "adapter",
        "available": _DEERFLOW_AVAILABLE,
        "load_error": _DEERFLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deerflow_available",
            "deerflow_memory_add",
            "deerflow_memory_search",
        ],
    }


__all__ = [
    "is_deerflow_available",
    "deerflow_memory_add",
    "deerflow_memory_search",
    "deerflow_get_info",
]

if _DEERFLOW_AVAILABLE:
    _logger.info("DeerFlow adapter configured")
else:
    _logger.debug("DeerFlow adapter not configured")
