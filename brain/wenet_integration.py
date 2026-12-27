"""WeNet integration for OKTIMAS.

WeNet (unverified) [213] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wenet-e2e/wenet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WENET_URL',)
_WENET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WENET_ENDPOINT = _val
        break
_WENET_AVAILABLE = bool(_WENET_ENDPOINT)
_WENET_IMPORT_ERROR = None if _WENET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WeNet adapter"
)


_logger = logging.getLogger("oktimas.wenet")


def is_wenet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WENET_AVAILABLE


def wenet_memory_add(text: str, namespace: str = "wenet") -> str:
    """Store a note in the OKTIMAS memory layer under the WeNet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wenet_memory_search(query: str, namespace: str = "wenet", k: int = 3) -> list:
    """Search OKTIMAS memory for WeNet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wenet_get_info() -> dict:
    """Return WeNet integration info for discovery/registry."""
    return {
        "name": "WeNet",
        "repo": "https://github.com/wenet-e2e/wenet",
        "license": "unverified",
        "kind": "adapter",
        "available": _WENET_AVAILABLE,
        "load_error": _WENET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wenet_available",
            "wenet_memory_add",
            "wenet_memory_search",
        ],
    }


__all__ = [
    "is_wenet_available",
    "wenet_memory_add",
    "wenet_memory_search",
    "wenet_get_info",
]

if _WENET_AVAILABLE:
    _logger.info("WeNet adapter configured")
else:
    _logger.debug("WeNet adapter not configured")
