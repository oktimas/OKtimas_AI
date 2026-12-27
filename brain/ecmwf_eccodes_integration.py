"""ecmwf/eccodes integration for OKTIMAS.

ecmwf/eccodes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ecmwf/eccodes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECMWF_ECCODES_URL',)
_ECMWF_ECCODES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECMWF_ECCODES_ENDPOINT = _val
        break
_ECMWF_ECCODES_AVAILABLE = bool(_ECMWF_ECCODES_ENDPOINT)
_ECMWF_ECCODES_IMPORT_ERROR = None if _ECMWF_ECCODES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ecmwf/eccodes adapter"
)


_logger = logging.getLogger("oktimas.ecmwf_eccodes")


def is_ecmwf_eccodes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECMWF_ECCODES_AVAILABLE


def ecmwf_eccodes_memory_add(text: str, namespace: str = "ecmwf_eccodes") -> str:
    """Store a note in the OKTIMAS memory layer under the ecmwf/eccodes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ecmwf_eccodes_memory_search(query: str, namespace: str = "ecmwf_eccodes", k: int = 3) -> list:
    """Search OKTIMAS memory for ecmwf/eccodes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ecmwf_eccodes_get_info() -> dict:
    """Return ecmwf/eccodes integration info for discovery/registry."""
    return {
        "name": "ecmwf/eccodes",
        "repo": "https://github.com/ecmwf/eccodes",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECMWF_ECCODES_AVAILABLE,
        "load_error": _ECMWF_ECCODES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ecmwf_eccodes_available",
            "ecmwf_eccodes_memory_add",
            "ecmwf_eccodes_memory_search",
        ],
    }


__all__ = [
    "is_ecmwf_eccodes_available",
    "ecmwf_eccodes_memory_add",
    "ecmwf_eccodes_memory_search",
    "ecmwf_eccodes_get_info",
]

if _ECMWF_ECCODES_AVAILABLE:
    _logger.info("ecmwf/eccodes adapter configured")
else:
    _logger.debug("ecmwf/eccodes adapter not configured")
