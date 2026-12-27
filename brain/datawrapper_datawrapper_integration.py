"""datawrapper/datawrapper integration for OKTIMAS.

datawrapper/datawrapper (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawrapper/datawrapper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATAWRAPPER_DATAWRAPPER_URL',)
_DATAWRAPPER_DATAWRAPPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATAWRAPPER_DATAWRAPPER_ENDPOINT = _val
        break
_DATAWRAPPER_DATAWRAPPER_AVAILABLE = bool(_DATAWRAPPER_DATAWRAPPER_ENDPOINT)
_DATAWRAPPER_DATAWRAPPER_IMPORT_ERROR = None if _DATAWRAPPER_DATAWRAPPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the datawrapper/datawrapper adapter"
)


_logger = logging.getLogger("oktimas.datawrapper_datawrapper")


def is_datawrapper_datawrapper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATAWRAPPER_DATAWRAPPER_AVAILABLE


def datawrapper_datawrapper_memory_add(text: str, namespace: str = "datawrapper_datawrapper") -> str:
    """Store a note in the OKTIMAS memory layer under the datawrapper/datawrapper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datawrapper_datawrapper_memory_search(query: str, namespace: str = "datawrapper_datawrapper", k: int = 3) -> list:
    """Search OKTIMAS memory for datawrapper/datawrapper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datawrapper_datawrapper_get_info() -> dict:
    """Return datawrapper/datawrapper integration info for discovery/registry."""
    return {
        "name": "datawrapper/datawrapper",
        "repo": "https://github.com/datawrapper/datawrapper",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATAWRAPPER_DATAWRAPPER_AVAILABLE,
        "load_error": _DATAWRAPPER_DATAWRAPPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_datawrapper_datawrapper_available",
            "datawrapper_datawrapper_memory_add",
            "datawrapper_datawrapper_memory_search",
        ],
    }


__all__ = [
    "is_datawrapper_datawrapper_available",
    "datawrapper_datawrapper_memory_add",
    "datawrapper_datawrapper_memory_search",
    "datawrapper_datawrapper_get_info",
]

if _DATAWRAPPER_DATAWRAPPER_AVAILABLE:
    _logger.info("datawrapper/datawrapper adapter configured")
else:
    _logger.debug("datawrapper/datawrapper adapter not configured")
