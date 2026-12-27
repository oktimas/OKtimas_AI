"""browser-hands integration for OKTIMAS.

browser-hands (MIT) [34] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/214140846/browser-hands

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSER_HANDS_I_URL',)
_BROWSER_HANDS_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSER_HANDS_I_ENDPOINT = _val
        break
_BROWSER_HANDS_I_AVAILABLE = bool(_BROWSER_HANDS_I_ENDPOINT)
_BROWSER_HANDS_I_IMPORT_ERROR = None if _BROWSER_HANDS_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the browser-hands adapter"
)


_logger = logging.getLogger("oktimas.browser_hands_i")


def is_browser_hands_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSER_HANDS_I_AVAILABLE


def browser_hands_i_memory_add(text: str, namespace: str = "browser_hands_i") -> str:
    """Store a note in the OKTIMAS memory layer under the browser-hands namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_hands_i_memory_search(query: str, namespace: str = "browser_hands_i", k: int = 3) -> list:
    """Search OKTIMAS memory for browser-hands notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_hands_i_get_info() -> dict:
    """Return browser-hands integration info for discovery/registry."""
    return {
        "name": "browser-hands",
        "repo": "https://github.com/214140846/browser-hands",
        "license": "MIT",
        "kind": "adapter",
        "available": _BROWSER_HANDS_I_AVAILABLE,
        "load_error": _BROWSER_HANDS_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browser_hands_i_available",
            "browser_hands_i_memory_add",
            "browser_hands_i_memory_search",
        ],
    }


__all__ = [
    "is_browser_hands_i_available",
    "browser_hands_i_memory_add",
    "browser_hands_i_memory_search",
    "browser_hands_i_get_info",
]

if _BROWSER_HANDS_I_AVAILABLE:
    _logger.info("browser-hands adapter configured")
else:
    _logger.debug("browser-hands adapter not configured")
