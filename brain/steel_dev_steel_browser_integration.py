"""steel-browser integration for OKTIMAS.

steel-browser (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/steel-dev/steel-browser

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STEEL_DEV_STEEL_BROWSER_URL',)
_STEEL_DEV_STEEL_BROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEEL_DEV_STEEL_BROWSER_ENDPOINT = _val
        break
_STEEL_DEV_STEEL_BROWSER_AVAILABLE = bool(_STEEL_DEV_STEEL_BROWSER_ENDPOINT)
_STEEL_DEV_STEEL_BROWSER_IMPORT_ERROR = None if _STEEL_DEV_STEEL_BROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the steel-browser adapter"
)


_logger = logging.getLogger("oktimas.steel_dev_steel_browser")


def is_steel_dev_steel_browser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEEL_DEV_STEEL_BROWSER_AVAILABLE


def steel_dev_steel_browser_memory_add(text: str, namespace: str = "steel_dev_steel_browser") -> str:
    """Store a note in the OKTIMAS memory layer under the steel-browser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def steel_dev_steel_browser_memory_search(query: str, namespace: str = "steel_dev_steel_browser", k: int = 3) -> list:
    """Search OKTIMAS memory for steel-browser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def steel_dev_steel_browser_get_info() -> dict:
    """Return steel-browser integration info for discovery/registry."""
    return {
        "name": "steel-browser",
        "repo": "https://github.com/steel-dev/steel-browser",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _STEEL_DEV_STEEL_BROWSER_AVAILABLE,
        "load_error": _STEEL_DEV_STEEL_BROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_steel_dev_steel_browser_available",
            "steel_dev_steel_browser_memory_add",
            "steel_dev_steel_browser_memory_search",
        ],
    }


__all__ = [
    "is_steel_dev_steel_browser_available",
    "steel_dev_steel_browser_memory_add",
    "steel_dev_steel_browser_memory_search",
    "steel_dev_steel_browser_get_info",
]

if _STEEL_DEV_STEEL_BROWSER_AVAILABLE:
    _logger.info("steel-browser adapter configured")
else:
    _logger.debug("steel-browser adapter not configured")
