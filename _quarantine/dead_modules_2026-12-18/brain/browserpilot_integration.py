"""BrowserPilot integration for OKTIMAS.

BrowserPilot (MIT) [36] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ai-naymul/BrowserPilot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSERPILOT_URL',)
_BROWSERPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSERPILOT_ENDPOINT = _val
        break
_BROWSERPILOT_AVAILABLE = bool(_BROWSERPILOT_ENDPOINT)
_BROWSERPILOT_IMPORT_ERROR = None if _BROWSERPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BrowserPilot adapter"
)


_logger = logging.getLogger("oktimas.browserpilot")


def is_browserpilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSERPILOT_AVAILABLE


def browserpilot_memory_add(text: str, namespace: str = "browserpilot") -> str:
    """Store a note in the OKTIMAS memory layer under the BrowserPilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browserpilot_memory_search(query: str, namespace: str = "browserpilot", k: int = 3) -> list:
    """Search OKTIMAS memory for BrowserPilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browserpilot_get_info() -> dict:
    """Return BrowserPilot integration info for discovery/registry."""
    return {
        "name": "BrowserPilot",
        "repo": "https://github.com/ai-naymul/BrowserPilot",
        "license": "MIT",
        "kind": "adapter",
        "available": _BROWSERPILOT_AVAILABLE,
        "load_error": _BROWSERPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browserpilot_available",
            "browserpilot_memory_add",
            "browserpilot_memory_search",
        ],
    }


__all__ = [
    "is_browserpilot_available",
    "browserpilot_memory_add",
    "browserpilot_memory_search",
    "browserpilot_get_info",
]

if _BROWSERPILOT_AVAILABLE:
    _logger.info("BrowserPilot adapter configured")
else:
    _logger.debug("BrowserPilot adapter not configured")
