"""ecmwf/magics integration for OKTIMAS.

ecmwf/magics (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ecmwf/magics

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECMWF_MAGICS_URL',)
_ECMWF_MAGICS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECMWF_MAGICS_ENDPOINT = _val
        break
_ECMWF_MAGICS_AVAILABLE = bool(_ECMWF_MAGICS_ENDPOINT)
_ECMWF_MAGICS_IMPORT_ERROR = None if _ECMWF_MAGICS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ecmwf/magics adapter"
)


_logger = logging.getLogger("oktimas.ecmwf_magics")


def is_ecmwf_magics_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECMWF_MAGICS_AVAILABLE


def ecmwf_magics_memory_add(text: str, namespace: str = "ecmwf_magics") -> str:
    """Store a note in the OKTIMAS memory layer under the ecmwf/magics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ecmwf_magics_memory_search(query: str, namespace: str = "ecmwf_magics", k: int = 3) -> list:
    """Search OKTIMAS memory for ecmwf/magics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ecmwf_magics_get_info() -> dict:
    """Return ecmwf/magics integration info for discovery/registry."""
    return {
        "name": "ecmwf/magics",
        "repo": "https://github.com/ecmwf/magics",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECMWF_MAGICS_AVAILABLE,
        "load_error": _ECMWF_MAGICS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ecmwf_magics_available",
            "ecmwf_magics_memory_add",
            "ecmwf_magics_memory_search",
        ],
    }


__all__ = [
    "is_ecmwf_magics_available",
    "ecmwf_magics_memory_add",
    "ecmwf_magics_memory_search",
    "ecmwf_magics_get_info",
]

if _ECMWF_MAGICS_AVAILABLE:
    _logger.info("ecmwf/magics adapter configured")
else:
    _logger.debug("ecmwf/magics adapter not configured")
