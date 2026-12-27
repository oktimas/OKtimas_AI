"""Cognita integration for OKTIMAS.

Cognita (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/truefoundry/cognita

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COGNITA_URL',)
_COGNITA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGNITA_ENDPOINT = _val
        break
_COGNITA_AVAILABLE = bool(_COGNITA_ENDPOINT)
_COGNITA_IMPORT_ERROR = None if _COGNITA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cognita adapter"
)


_logger = logging.getLogger("oktimas.cognita")


def is_cognita_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGNITA_AVAILABLE


def cognita_memory_add(text: str, namespace: str = "cognita") -> str:
    """Store a note in the OKTIMAS memory layer under the Cognita namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cognita_memory_search(query: str, namespace: str = "cognita", k: int = 3) -> list:
    """Search OKTIMAS memory for Cognita notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cognita_get_info() -> dict:
    """Return Cognita integration info for discovery/registry."""
    return {
        "name": "Cognita",
        "repo": "https://github.com/truefoundry/cognita",
        "license": "unverified",
        "kind": "adapter",
        "available": _COGNITA_AVAILABLE,
        "load_error": _COGNITA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cognita_available",
            "cognita_memory_add",
            "cognita_memory_search",
        ],
    }


__all__ = [
    "is_cognita_available",
    "cognita_memory_add",
    "cognita_memory_search",
    "cognita_get_info",
]

if _COGNITA_AVAILABLE:
    _logger.info("Cognita adapter configured")
else:
    _logger.debug("Cognita adapter not configured")
