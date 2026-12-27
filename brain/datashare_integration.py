"""Datashare integration for OKTIMAS.

Datashare (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/icij/datashare

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATASHARE_URL',)
_DATASHARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATASHARE_ENDPOINT = _val
        break
_DATASHARE_AVAILABLE = bool(_DATASHARE_ENDPOINT)
_DATASHARE_IMPORT_ERROR = None if _DATASHARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Datashare adapter"
)


_logger = logging.getLogger("oktimas.datashare")


def is_datashare_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATASHARE_AVAILABLE


def datashare_memory_add(text: str, namespace: str = "datashare") -> str:
    """Store a note in the OKTIMAS memory layer under the Datashare namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datashare_memory_search(query: str, namespace: str = "datashare", k: int = 3) -> list:
    """Search OKTIMAS memory for Datashare notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datashare_get_info() -> dict:
    """Return Datashare integration info for discovery/registry."""
    return {
        "name": "Datashare",
        "repo": "https://github.com/icij/datashare",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATASHARE_AVAILABLE,
        "load_error": _DATASHARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_datashare_available",
            "datashare_memory_add",
            "datashare_memory_search",
        ],
    }


__all__ = [
    "is_datashare_available",
    "datashare_memory_add",
    "datashare_memory_search",
    "datashare_get_info",
]

if _DATASHARE_AVAILABLE:
    _logger.info("Datashare adapter configured")
else:
    _logger.debug("Datashare adapter not configured")
