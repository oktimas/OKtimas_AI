"""Browserless integration for OKTIMAS.

Browserless (unverified) [29] — optional Python package bridge with OKTIMAS memory.
https://github.com/browserless/browserless

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BROWSERLESS_AVAILABLE = False
_BROWSERLESS_IMPORT_ERROR = None
try:
    import browserless  # type: ignore
    _BROWSERLESS_AVAILABLE = True
    _BROWSERLESS_IMPORT_ERROR = None
except BaseException as exc:
    _BROWSERLESS_AVAILABLE = False
    _BROWSERLESS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.browserless")
_ENV_REQUIRED = ('BROWSERLESS_URL',)


def is_browserless_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BROWSERLESS_AVAILABLE


def browserless_memory_add(text: str, namespace: str = "browserless") -> str:
    """Store a note in the OKTIMAS memory layer under the Browserless namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browserless_memory_search(query: str, namespace: str = "browserless", k: int = 3) -> list:
    """Search OKTIMAS memory for Browserless notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browserless_get_info() -> dict:
    """Return Browserless integration info for discovery/registry."""
    info = {
        "name": "Browserless",
        "repo": "https://github.com/browserless/browserless",
        "license": "unverified",
        "package": "browserless",
        "available": _BROWSERLESS_AVAILABLE,
        "load_error": _BROWSERLESS_IMPORT_ERROR,
        "capabilities": [
            "is_browserless_available",
            "browserless_memory_add",
            "browserless_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_browserless_available",
    "browserless_memory_add",
    "browserless_memory_search",
    "browserless_get_info",
]

if _BROWSERLESS_AVAILABLE:
    _logger.info("Browserless integration loaded")
else:
    _logger.debug("Browserless not available - no-op bridge")
