"""WasmEdge integration for OKTIMAS.

WasmEdge (unverified) [367] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WasmEdge/WasmEdge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WASMEDGE_URL',)
_WASMEDGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WASMEDGE_ENDPOINT = _val
        break
_WASMEDGE_AVAILABLE = bool(_WASMEDGE_ENDPOINT)
_WASMEDGE_IMPORT_ERROR = None if _WASMEDGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WasmEdge adapter"
)


_logger = logging.getLogger("oktimas.wasmedge")


def is_wasmedge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WASMEDGE_AVAILABLE


def wasmedge_memory_add(text: str, namespace: str = "wasmedge") -> str:
    """Store a note in the OKTIMAS memory layer under the WasmEdge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wasmedge_memory_search(query: str, namespace: str = "wasmedge", k: int = 3) -> list:
    """Search OKTIMAS memory for WasmEdge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wasmedge_get_info() -> dict:
    """Return WasmEdge integration info for discovery/registry."""
    return {
        "name": "WasmEdge",
        "repo": "https://github.com/WasmEdge/WasmEdge",
        "license": "unverified",
        "kind": "adapter",
        "available": _WASMEDGE_AVAILABLE,
        "load_error": _WASMEDGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wasmedge_available",
            "wasmedge_memory_add",
            "wasmedge_memory_search",
        ],
    }


__all__ = [
    "is_wasmedge_available",
    "wasmedge_memory_add",
    "wasmedge_memory_search",
    "wasmedge_get_info",
]

if _WASMEDGE_AVAILABLE:
    _logger.info("WasmEdge adapter configured")
else:
    _logger.debug("WasmEdge adapter not configured")
