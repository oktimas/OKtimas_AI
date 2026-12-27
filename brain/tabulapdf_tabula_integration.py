"""tabulapdf/tabula integration for OKTIMAS.

tabulapdf/tabula (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tabulapdf/tabula

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABULAPDF_TABULA_URL',)
_TABULAPDF_TABULA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABULAPDF_TABULA_ENDPOINT = _val
        break
_TABULAPDF_TABULA_AVAILABLE = bool(_TABULAPDF_TABULA_ENDPOINT)
_TABULAPDF_TABULA_IMPORT_ERROR = None if _TABULAPDF_TABULA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tabulapdf/tabula adapter"
)


_logger = logging.getLogger("oktimas.tabulapdf_tabula")


def is_tabulapdf_tabula_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABULAPDF_TABULA_AVAILABLE


def tabulapdf_tabula_memory_add(text: str, namespace: str = "tabulapdf_tabula") -> str:
    """Store a note in the OKTIMAS memory layer under the tabulapdf/tabula namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabulapdf_tabula_memory_search(query: str, namespace: str = "tabulapdf_tabula", k: int = 3) -> list:
    """Search OKTIMAS memory for tabulapdf/tabula notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabulapdf_tabula_get_info() -> dict:
    """Return tabulapdf/tabula integration info for discovery/registry."""
    return {
        "name": "tabulapdf/tabula",
        "repo": "https://github.com/tabulapdf/tabula",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABULAPDF_TABULA_AVAILABLE,
        "load_error": _TABULAPDF_TABULA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabulapdf_tabula_available",
            "tabulapdf_tabula_memory_add",
            "tabulapdf_tabula_memory_search",
        ],
    }


__all__ = [
    "is_tabulapdf_tabula_available",
    "tabulapdf_tabula_memory_add",
    "tabulapdf_tabula_memory_search",
    "tabulapdf_tabula_get_info",
]

if _TABULAPDF_TABULA_AVAILABLE:
    _logger.info("tabulapdf/tabula adapter configured")
else:
    _logger.debug("tabulapdf/tabula adapter not configured")
