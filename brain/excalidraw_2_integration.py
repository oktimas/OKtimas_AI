"""excalidraw integration for OKTIMAS.

excalidraw (unverified) [1401] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/excalidraw/excalidraw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EXCALIDRAW_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXCALIDRAW_2_ENDPOINT = _val
        break
_EXCALIDRAW_2_AVAILABLE = bool(_EXCALIDRAW_2_ENDPOINT)
_EXCALIDRAW_2_IMPORT_ERROR = None if _EXCALIDRAW_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the excalidraw adapter"
)


_logger = logging.getLogger("oktimas.excalidraw_2")


def is_excalidraw_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXCALIDRAW_2_AVAILABLE


def excalidraw_2_memory_add(text: str, namespace: str = "excalidraw_2") -> str:
    """Store a note in the OKTIMAS memory layer under the excalidraw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def excalidraw_2_memory_search(query: str, namespace: str = "excalidraw_2", k: int = 3) -> list:
    """Search OKTIMAS memory for excalidraw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def excalidraw_2_get_info() -> dict:
    """Return excalidraw integration info for discovery/registry."""
    return {
        "name": "excalidraw",
        "repo": "https://github.com/excalidraw/excalidraw",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXCALIDRAW_2_AVAILABLE,
        "load_error": _EXCALIDRAW_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_excalidraw_2_available",
            "excalidraw_2_memory_add",
            "excalidraw_2_memory_search",
        ],
    }


__all__ = [
    "is_excalidraw_2_available",
    "excalidraw_2_memory_add",
    "excalidraw_2_memory_search",
    "excalidraw_2_get_info",
]

if _EXCALIDRAW_2_AVAILABLE:
    _logger.info("excalidraw adapter configured")
else:
    _logger.debug("excalidraw adapter not configured")
