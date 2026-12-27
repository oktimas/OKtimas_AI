"""camofox-browser integration for OKTIMAS.

camofox-browser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jo-inc/camofox-browser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAMOFOX_BROWSER_URL',)
_CAMOFOX_BROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMOFOX_BROWSER_ENDPOINT = _val
        break
_CAMOFOX_BROWSER_AVAILABLE = bool(_CAMOFOX_BROWSER_ENDPOINT)
_CAMOFOX_BROWSER_IMPORT_ERROR = None if _CAMOFOX_BROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the camofox-browser adapter"
)


_logger = logging.getLogger("oktimas.camofox_browser")


def is_camofox_browser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMOFOX_BROWSER_AVAILABLE


def camofox_browser_memory_add(text: str, namespace: str = "camofox_browser") -> str:
    """Store a note in the OKTIMAS memory layer under the camofox-browser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camofox_browser_memory_search(query: str, namespace: str = "camofox_browser", k: int = 3) -> list:
    """Search OKTIMAS memory for camofox-browser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camofox_browser_get_info() -> dict:
    """Return camofox-browser integration info for discovery/registry."""
    return {
        "name": "camofox-browser",
        "repo": "https://github.com/jo-inc/camofox-browser",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAMOFOX_BROWSER_AVAILABLE,
        "load_error": _CAMOFOX_BROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_camofox_browser_available",
            "camofox_browser_memory_add",
            "camofox_browser_memory_search",
        ],
    }


__all__ = [
    "is_camofox_browser_available",
    "camofox_browser_memory_add",
    "camofox_browser_memory_search",
    "camofox_browser_get_info",
]

if _CAMOFOX_BROWSER_AVAILABLE:
    _logger.info("camofox-browser adapter configured")
else:
    _logger.debug("camofox-browser adapter not configured")
