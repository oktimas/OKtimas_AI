"""jaaz integration for OKTIMAS.

jaaz (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/11cafe/jaaz

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JAAZ_URL',)
_JAAZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JAAZ_ENDPOINT = _val
        break
_JAAZ_AVAILABLE = bool(_JAAZ_ENDPOINT)
_JAAZ_IMPORT_ERROR = None if _JAAZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jaaz adapter"
)


_logger = logging.getLogger("oktimas.jaaz")


def is_jaaz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JAAZ_AVAILABLE


def jaaz_memory_add(text: str, namespace: str = "jaaz") -> str:
    """Store a note in the OKTIMAS memory layer under the jaaz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jaaz_memory_search(query: str, namespace: str = "jaaz", k: int = 3) -> list:
    """Search OKTIMAS memory for jaaz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jaaz_get_info() -> dict:
    """Return jaaz integration info for discovery/registry."""
    return {
        "name": "jaaz",
        "repo": "https://github.com/11cafe/jaaz",
        "license": "unverified",
        "kind": "adapter",
        "available": _JAAZ_AVAILABLE,
        "load_error": _JAAZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jaaz_available",
            "jaaz_memory_add",
            "jaaz_memory_search",
        ],
    }


__all__ = [
    "is_jaaz_available",
    "jaaz_memory_add",
    "jaaz_memory_search",
    "jaaz_get_info",
]

if _JAAZ_AVAILABLE:
    _logger.info("jaaz adapter configured")
else:
    _logger.debug("jaaz adapter not configured")
