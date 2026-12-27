"""Sakai integration for OKTIMAS.

Sakai (unverified) [1040] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sakaiproject/sakai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SAKAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAKAI_ENDPOINT = _val
        break
_SAKAI_AVAILABLE = bool(_SAKAI_ENDPOINT)
_SAKAI_IMPORT_ERROR = None if _SAKAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Sakai adapter"
)


_logger = logging.getLogger("oktimas.sakai")


def is_sakai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAKAI_AVAILABLE


def sakai_memory_add(text: str, namespace: str = "sakai") -> str:
    """Store a note in the OKTIMAS memory layer under the Sakai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sakai_memory_search(query: str, namespace: str = "sakai", k: int = 3) -> list:
    """Search OKTIMAS memory for Sakai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sakai_get_info() -> dict:
    """Return Sakai integration info for discovery/registry."""
    return {
        "name": "Sakai",
        "repo": "https://github.com/sakaiproject/sakai",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAKAI_AVAILABLE,
        "load_error": _SAKAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sakai_available",
            "sakai_memory_add",
            "sakai_memory_search",
        ],
    }


__all__ = [
    "is_sakai_available",
    "sakai_memory_add",
    "sakai_memory_search",
    "sakai_get_info",
]

if _SAKAI_AVAILABLE:
    _logger.info("Sakai adapter configured")
else:
    _logger.debug("Sakai adapter not configured")
