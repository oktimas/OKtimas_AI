"""Octo integration for OKTIMAS.

Octo (unverified) [513] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/octo-models/octo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OCTO_URL',)
_OCTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCTO_ENDPOINT = _val
        break
_OCTO_AVAILABLE = bool(_OCTO_ENDPOINT)
_OCTO_IMPORT_ERROR = None if _OCTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Octo adapter"
)


_logger = logging.getLogger("oktimas.octo")


def is_octo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCTO_AVAILABLE


def octo_memory_add(text: str, namespace: str = "octo") -> str:
    """Store a note in the OKTIMAS memory layer under the Octo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def octo_memory_search(query: str, namespace: str = "octo", k: int = 3) -> list:
    """Search OKTIMAS memory for Octo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def octo_get_info() -> dict:
    """Return Octo integration info for discovery/registry."""
    return {
        "name": "Octo",
        "repo": "https://github.com/octo-models/octo",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCTO_AVAILABLE,
        "load_error": _OCTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_octo_available",
            "octo_memory_add",
            "octo_memory_search",
        ],
    }


__all__ = [
    "is_octo_available",
    "octo_memory_add",
    "octo_memory_search",
    "octo_get_info",
]

if _OCTO_AVAILABLE:
    _logger.info("Octo adapter configured")
else:
    _logger.debug("Octo adapter not configured")
