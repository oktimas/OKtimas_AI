"""JabRef/jabref integration for OKTIMAS.

JabRef/jabref (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JabRef/jabref

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JABREF_JABREF_URL',)
_JABREF_JABREF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JABREF_JABREF_ENDPOINT = _val
        break
_JABREF_JABREF_AVAILABLE = bool(_JABREF_JABREF_ENDPOINT)
_JABREF_JABREF_IMPORT_ERROR = None if _JABREF_JABREF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JabRef/jabref adapter"
)


_logger = logging.getLogger("oktimas.jabref_jabref")


def is_jabref_jabref_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JABREF_JABREF_AVAILABLE


def jabref_jabref_memory_add(text: str, namespace: str = "jabref_jabref") -> str:
    """Store a note in the OKTIMAS memory layer under the JabRef/jabref namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jabref_jabref_memory_search(query: str, namespace: str = "jabref_jabref", k: int = 3) -> list:
    """Search OKTIMAS memory for JabRef/jabref notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jabref_jabref_get_info() -> dict:
    """Return JabRef/jabref integration info for discovery/registry."""
    return {
        "name": "JabRef/jabref",
        "repo": "https://github.com/JabRef/jabref",
        "license": "unverified",
        "kind": "adapter",
        "available": _JABREF_JABREF_AVAILABLE,
        "load_error": _JABREF_JABREF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jabref_jabref_available",
            "jabref_jabref_memory_add",
            "jabref_jabref_memory_search",
        ],
    }


__all__ = [
    "is_jabref_jabref_available",
    "jabref_jabref_memory_add",
    "jabref_jabref_memory_search",
    "jabref_jabref_get_info",
]

if _JABREF_JABREF_AVAILABLE:
    _logger.info("JabRef/jabref adapter configured")
else:
    _logger.debug("JabRef/jabref adapter not configured")
