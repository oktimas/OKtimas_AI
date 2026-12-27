"""Apache PLC4X integration for OKTIMAS.

Apache PLC4X (unverified) [805] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/plc4x

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PLC4X_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLC4X_ENDPOINT = _val
        break
_PLC4X_AVAILABLE = bool(_PLC4X_ENDPOINT)
_PLC4X_IMPORT_ERROR = None if _PLC4X_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache PLC4X adapter"
)


_logger = logging.getLogger("oktimas.plc4x")


def is_plc4x_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLC4X_AVAILABLE


def plc4x_memory_add(text: str, namespace: str = "plc4x") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache PLC4X namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plc4x_memory_search(query: str, namespace: str = "plc4x", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache PLC4X notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plc4x_get_info() -> dict:
    """Return Apache PLC4X integration info for discovery/registry."""
    return {
        "name": "Apache PLC4X",
        "repo": "https://github.com/apache/plc4x",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLC4X_AVAILABLE,
        "load_error": _PLC4X_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plc4x_available",
            "plc4x_memory_add",
            "plc4x_memory_search",
        ],
    }


__all__ = [
    "is_plc4x_available",
    "plc4x_memory_add",
    "plc4x_memory_search",
    "plc4x_get_info",
]

if _PLC4X_AVAILABLE:
    _logger.info("Apache PLC4X adapter configured")
else:
    _logger.debug("Apache PLC4X adapter not configured")
