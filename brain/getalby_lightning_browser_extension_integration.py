"""getAlby/lightning-browser-extension integration for OKTIMAS.

getAlby/lightning-browser-extension (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getalby/lightning-browser-extension

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETALBY_LIGHTNING_BROWSER_EXTENSION_URL',)
_GETALBY_LIGHTNING_BROWSER_EXTENSION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETALBY_LIGHTNING_BROWSER_EXTENSION_ENDPOINT = _val
        break
_GETALBY_LIGHTNING_BROWSER_EXTENSION_AVAILABLE = bool(_GETALBY_LIGHTNING_BROWSER_EXTENSION_ENDPOINT)
_GETALBY_LIGHTNING_BROWSER_EXTENSION_IMPORT_ERROR = None if _GETALBY_LIGHTNING_BROWSER_EXTENSION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the getAlby/lightning-browser-extension adapter"
)


_logger = logging.getLogger("oktimas.getalby_lightning_browser_extension")


def is_getalby_lightning_browser_extension_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETALBY_LIGHTNING_BROWSER_EXTENSION_AVAILABLE


def getalby_lightning_browser_extension_memory_add(text: str, namespace: str = "getalby_lightning_browser_extension") -> str:
    """Store a note in the OKTIMAS memory layer under the getAlby/lightning-browser-extension namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getalby_lightning_browser_extension_memory_search(query: str, namespace: str = "getalby_lightning_browser_extension", k: int = 3) -> list:
    """Search OKTIMAS memory for getAlby/lightning-browser-extension notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getalby_lightning_browser_extension_get_info() -> dict:
    """Return getAlby/lightning-browser-extension integration info for discovery/registry."""
    return {
        "name": "getAlby/lightning-browser-extension",
        "repo": "https://github.com/getalby/lightning-browser-extension",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETALBY_LIGHTNING_BROWSER_EXTENSION_AVAILABLE,
        "load_error": _GETALBY_LIGHTNING_BROWSER_EXTENSION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getalby_lightning_browser_extension_available",
            "getalby_lightning_browser_extension_memory_add",
            "getalby_lightning_browser_extension_memory_search",
        ],
    }


__all__ = [
    "is_getalby_lightning_browser_extension_available",
    "getalby_lightning_browser_extension_memory_add",
    "getalby_lightning_browser_extension_memory_search",
    "getalby_lightning_browser_extension_get_info",
]

if _GETALBY_LIGHTNING_BROWSER_EXTENSION_AVAILABLE:
    _logger.info("getAlby/lightning-browser-extension adapter configured")
else:
    _logger.debug("getAlby/lightning-browser-extension adapter not configured")
