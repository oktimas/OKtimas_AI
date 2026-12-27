"""Cypress integration for OKTIMAS.

Cypress (unverified) [55] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cypress-io/cypress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CYPRESS_URL',)
_CYPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CYPRESS_ENDPOINT = _val
        break
_CYPRESS_AVAILABLE = bool(_CYPRESS_ENDPOINT)
_CYPRESS_IMPORT_ERROR = None if _CYPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cypress adapter"
)


_logger = logging.getLogger("oktimas.cypress")


def is_cypress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CYPRESS_AVAILABLE


def cypress_memory_add(text: str, namespace: str = "cypress") -> str:
    """Store a note in the OKTIMAS memory layer under the Cypress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cypress_memory_search(query: str, namespace: str = "cypress", k: int = 3) -> list:
    """Search OKTIMAS memory for Cypress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cypress_get_info() -> dict:
    """Return Cypress integration info for discovery/registry."""
    return {
        "name": "Cypress",
        "repo": "https://github.com/cypress-io/cypress",
        "license": "unverified",
        "kind": "adapter",
        "available": _CYPRESS_AVAILABLE,
        "load_error": _CYPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cypress_available",
            "cypress_memory_add",
            "cypress_memory_search",
        ],
    }


__all__ = [
    "is_cypress_available",
    "cypress_memory_add",
    "cypress_memory_search",
    "cypress_get_info",
]

if _CYPRESS_AVAILABLE:
    _logger.info("Cypress adapter configured")
else:
    _logger.debug("Cypress adapter not configured")
