"""browser integration for OKTIMAS.

browser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightpanda-io/browser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSER_URL',)
_BROWSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSER_ENDPOINT = _val
        break
_BROWSER_AVAILABLE = bool(_BROWSER_ENDPOINT)
_BROWSER_IMPORT_ERROR = None if _BROWSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the browser adapter"
)


_logger = logging.getLogger("oktimas.browser")


def is_browser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSER_AVAILABLE


def browser_memory_add(text: str, namespace: str = "browser") -> str:
    """Store a note in the OKTIMAS memory layer under the browser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_memory_search(query: str, namespace: str = "browser", k: int = 3) -> list:
    """Search OKTIMAS memory for browser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_get_info() -> dict:
    """Return browser integration info for discovery/registry."""
    return {
        "name": "browser",
        "repo": "https://github.com/lightpanda-io/browser",
        "license": "unverified",
        "kind": "adapter",
        "available": _BROWSER_AVAILABLE,
        "load_error": _BROWSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browser_available",
            "browser_memory_add",
            "browser_memory_search",
        ],
    }


__all__ = [
    "is_browser_available",
    "browser_memory_add",
    "browser_memory_search",
    "browser_get_info",
]

if _BROWSER_AVAILABLE:
    _logger.info("browser adapter configured")
else:
    _logger.debug("browser adapter not configured")
