"""Playwright Python integration for OKTIMAS.

Playwright Python (unverified) [30] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/playwright-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLAYWRIGHT_PYTHON_URL',)
_PLAYWRIGHT_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLAYWRIGHT_PYTHON_ENDPOINT = _val
        break
_PLAYWRIGHT_PYTHON_AVAILABLE = bool(_PLAYWRIGHT_PYTHON_ENDPOINT)
_PLAYWRIGHT_PYTHON_IMPORT_ERROR = None if _PLAYWRIGHT_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Playwright Python adapter"
)


_logger = logging.getLogger("oktimas.playwright_python")


def is_playwright_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLAYWRIGHT_PYTHON_AVAILABLE


def playwright_python_memory_add(text: str, namespace: str = "playwright_python") -> str:
    """Store a note in the OKTIMAS memory layer under the Playwright Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def playwright_python_memory_search(query: str, namespace: str = "playwright_python", k: int = 3) -> list:
    """Search OKTIMAS memory for Playwright Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def playwright_python_get_info() -> dict:
    """Return Playwright Python integration info for discovery/registry."""
    return {
        "name": "Playwright Python",
        "repo": "https://github.com/microsoft/playwright-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLAYWRIGHT_PYTHON_AVAILABLE,
        "load_error": _PLAYWRIGHT_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_playwright_python_available",
            "playwright_python_memory_add",
            "playwright_python_memory_search",
        ],
    }


__all__ = [
    "is_playwright_python_available",
    "playwright_python_memory_add",
    "playwright_python_memory_search",
    "playwright_python_get_info",
]

if _PLAYWRIGHT_PYTHON_AVAILABLE:
    _logger.info("Playwright Python adapter configured")
else:
    _logger.debug("Playwright Python adapter not configured")
