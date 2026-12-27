"""browser-harness integration for OKTIMAS.

browser-harness (MIT) [78] — optional Python package bridge with OKTIMAS memory.
https://github.com/browser-use/browser-harness

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BROWSER_HARNESS_I_AVAILABLE = False
_BROWSER_HARNESS_I_IMPORT_ERROR = None
try:
    import browser_harness  # type: ignore
    _BROWSER_HARNESS_I_AVAILABLE = True
    _BROWSER_HARNESS_I_IMPORT_ERROR = None
except BaseException as exc:
    _BROWSER_HARNESS_I_AVAILABLE = False
    _BROWSER_HARNESS_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.browser_harness_i")
_ENV_REQUIRED = ('BROWSER_HARNESS_I_URL',)


def is_browser_harness_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BROWSER_HARNESS_I_AVAILABLE


def browser_harness_i_memory_add(text: str, namespace: str = "browser_harness_i") -> str:
    """Store a note in the OKTIMAS memory layer under the browser-harness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_harness_i_memory_search(query: str, namespace: str = "browser_harness_i", k: int = 3) -> list:
    """Search OKTIMAS memory for browser-harness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_harness_i_get_info() -> dict:
    """Return browser-harness integration info for discovery/registry."""
    info = {
        "name": "browser-harness",
        "repo": "https://github.com/browser-use/browser-harness",
        "license": "MIT",
        "package": "browser-harness",
        "available": _BROWSER_HARNESS_I_AVAILABLE,
        "load_error": _BROWSER_HARNESS_I_IMPORT_ERROR,
        "capabilities": [
            "is_browser_harness_i_available",
            "browser_harness_i_memory_add",
            "browser_harness_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_browser_harness_i_available",
    "browser_harness_i_memory_add",
    "browser_harness_i_memory_search",
    "browser_harness_i_get_info",
]

if _BROWSER_HARNESS_I_AVAILABLE:
    _logger.info("browser-harness integration loaded")
else:
    _logger.debug("browser-harness not available - no-op bridge")
