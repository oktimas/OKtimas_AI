"""browser-harness integration for OKTIMAS.

browser-harness (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browser-use/browser-harness

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSER_USE_BROWSER_HARNESS_URL',)
_BROWSER_USE_BROWSER_HARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSER_USE_BROWSER_HARNESS_ENDPOINT = _val
        break
_BROWSER_USE_BROWSER_HARNESS_AVAILABLE = bool(_BROWSER_USE_BROWSER_HARNESS_ENDPOINT)
_BROWSER_USE_BROWSER_HARNESS_IMPORT_ERROR = None if _BROWSER_USE_BROWSER_HARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the browser-harness adapter"
)


_logger = logging.getLogger("oktimas.browser_use_browser_harness")


def is_browser_use_browser_harness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSER_USE_BROWSER_HARNESS_AVAILABLE


def browser_use_browser_harness_memory_add(text: str, namespace: str = "browser_use_browser_harness") -> str:
    """Store a note in the OKTIMAS memory layer under the browser-harness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_use_browser_harness_memory_search(query: str, namespace: str = "browser_use_browser_harness", k: int = 3) -> list:
    """Search OKTIMAS memory for browser-harness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_use_browser_harness_get_info() -> dict:
    """Return browser-harness integration info for discovery/registry."""
    return {
        "name": "browser-harness",
        "repo": "https://github.com/browser-use/browser-harness",
        "license": "MIT",
        "kind": "adapter",
        "available": _BROWSER_USE_BROWSER_HARNESS_AVAILABLE,
        "load_error": _BROWSER_USE_BROWSER_HARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browser_use_browser_harness_available",
            "browser_use_browser_harness_memory_add",
            "browser_use_browser_harness_memory_search",
        ],
    }


__all__ = [
    "is_browser_use_browser_harness_available",
    "browser_use_browser_harness_memory_add",
    "browser_use_browser_harness_memory_search",
    "browser_use_browser_harness_get_info",
]

if _BROWSER_USE_BROWSER_HARNESS_AVAILABLE:
    _logger.info("browser-harness adapter configured")
else:
    _logger.debug("browser-harness adapter not configured")
