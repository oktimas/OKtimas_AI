"""Roo Code integration for OKTIMAS.

Roo Code (unverified) [455] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RooCodeInc/Roo-Code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ROO_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROO_CODE_ENDPOINT = _val
        break
_ROO_CODE_AVAILABLE = bool(_ROO_CODE_ENDPOINT)
_ROO_CODE_IMPORT_ERROR = None if _ROO_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Roo Code adapter"
)


_logger = logging.getLogger("oktimas.roo_code")


def is_roo_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROO_CODE_AVAILABLE


def roo_code_memory_add(text: str, namespace: str = "roo_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Roo Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def roo_code_memory_search(query: str, namespace: str = "roo_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Roo Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def roo_code_get_info() -> dict:
    """Return Roo Code integration info for discovery/registry."""
    return {
        "name": "Roo Code",
        "repo": "https://github.com/RooCodeInc/Roo-Code",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROO_CODE_AVAILABLE,
        "load_error": _ROO_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_roo_code_available",
            "roo_code_memory_add",
            "roo_code_memory_search",
        ],
    }


__all__ = [
    "is_roo_code_available",
    "roo_code_memory_add",
    "roo_code_memory_search",
    "roo_code_get_info",
]

if _ROO_CODE_AVAILABLE:
    _logger.info("Roo Code adapter configured")
else:
    _logger.debug("Roo Code adapter not configured")
