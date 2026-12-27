"""jamovi integration for OKTIMAS.

jamovi (unverified) [1429] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jamovi/jamovi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JAMOVI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JAMOVI_ENDPOINT = _val
        break
_JAMOVI_AVAILABLE = bool(_JAMOVI_ENDPOINT)
_JAMOVI_IMPORT_ERROR = None if _JAMOVI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jamovi adapter"
)


_logger = logging.getLogger("oktimas.jamovi")


def is_jamovi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JAMOVI_AVAILABLE


def jamovi_memory_add(text: str, namespace: str = "jamovi") -> str:
    """Store a note in the OKTIMAS memory layer under the jamovi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jamovi_memory_search(query: str, namespace: str = "jamovi", k: int = 3) -> list:
    """Search OKTIMAS memory for jamovi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jamovi_get_info() -> dict:
    """Return jamovi integration info for discovery/registry."""
    return {
        "name": "jamovi",
        "repo": "https://github.com/jamovi/jamovi",
        "license": "unverified",
        "kind": "adapter",
        "available": _JAMOVI_AVAILABLE,
        "load_error": _JAMOVI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jamovi_available",
            "jamovi_memory_add",
            "jamovi_memory_search",
        ],
    }


__all__ = [
    "is_jamovi_available",
    "jamovi_memory_add",
    "jamovi_memory_search",
    "jamovi_get_info",
]

if _JAMOVI_AVAILABLE:
    _logger.info("jamovi adapter configured")
else:
    _logger.debug("jamovi adapter not configured")
