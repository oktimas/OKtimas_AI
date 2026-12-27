"""inspector integration for OKTIMAS.

inspector (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modelcontextprotocol/inspector

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INSPECTOR_URL',)
_INSPECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSPECTOR_ENDPOINT = _val
        break
_INSPECTOR_AVAILABLE = bool(_INSPECTOR_ENDPOINT)
_INSPECTOR_IMPORT_ERROR = None if _INSPECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inspector adapter"
)


_logger = logging.getLogger("oktimas.inspector")


def is_inspector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSPECTOR_AVAILABLE


def inspector_memory_add(text: str, namespace: str = "inspector") -> str:
    """Store a note in the OKTIMAS memory layer under the inspector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inspector_memory_search(query: str, namespace: str = "inspector", k: int = 3) -> list:
    """Search OKTIMAS memory for inspector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inspector_get_info() -> dict:
    """Return inspector integration info for discovery/registry."""
    return {
        "name": "inspector",
        "repo": "https://github.com/modelcontextprotocol/inspector",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSPECTOR_AVAILABLE,
        "load_error": _INSPECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inspector_available",
            "inspector_memory_add",
            "inspector_memory_search",
        ],
    }


__all__ = [
    "is_inspector_available",
    "inspector_memory_add",
    "inspector_memory_search",
    "inspector_get_info",
]

if _INSPECTOR_AVAILABLE:
    _logger.info("inspector adapter configured")
else:
    _logger.debug("inspector adapter not configured")
