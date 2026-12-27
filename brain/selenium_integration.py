"""Selenium integration for OKTIMAS.

Selenium (Apache-2.0) [B82] — optional Python package bridge with OKTIMAS memory.
https://github.com/seleniumhq/selenium

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SELENIUM_AVAILABLE = False
_SELENIUM_IMPORT_ERROR = None
try:
    import selenium  # type: ignore
    _SELENIUM_AVAILABLE = True
    _SELENIUM_IMPORT_ERROR = None
except Exception as exc:
    _SELENIUM_AVAILABLE = False
    _SELENIUM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.selenium")
_ENV_REQUIRED = ()


def is_selenium_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SELENIUM_AVAILABLE


def selenium_memory_add(text: str, namespace: str = "selenium") -> str:
    """Store a note in the OKTIMAS memory layer under the Selenium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def selenium_memory_search(query: str, namespace: str = "selenium", k: int = 3) -> list:
    """Search OKTIMAS memory for Selenium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def selenium_get_info() -> dict:
    """Return Selenium integration info for discovery/registry."""
    info = {
        "name": "Selenium",
        "repo": "https://github.com/seleniumhq/selenium",
        "license": "Apache-2.0",
        "package": "selenium",
        "available": _SELENIUM_AVAILABLE,
        "load_error": _SELENIUM_IMPORT_ERROR,
        "capabilities": [
            "is_selenium_available",
            "selenium_memory_add",
            "selenium_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_selenium_available",
    "selenium_memory_add",
    "selenium_memory_search",
    "selenium_get_info",
]

if _SELENIUM_AVAILABLE:
    _logger.info("Selenium integration loaded")
else:
    _logger.debug("Selenium not available - no-op bridge")
