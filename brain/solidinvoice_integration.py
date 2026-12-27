"""SolidInvoice integration for OKTIMAS.

SolidInvoice (unverified) [573] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SolidInvoice/SolidInvoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOLIDINVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLIDINVOICE_ENDPOINT = _val
        break
_SOLIDINVOICE_AVAILABLE = bool(_SOLIDINVOICE_ENDPOINT)
_SOLIDINVOICE_IMPORT_ERROR = None if _SOLIDINVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SolidInvoice adapter"
)


_logger = logging.getLogger("oktimas.solidinvoice")


def is_solidinvoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLIDINVOICE_AVAILABLE


def solidinvoice_memory_add(text: str, namespace: str = "solidinvoice") -> str:
    """Store a note in the OKTIMAS memory layer under the SolidInvoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solidinvoice_memory_search(query: str, namespace: str = "solidinvoice", k: int = 3) -> list:
    """Search OKTIMAS memory for SolidInvoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solidinvoice_get_info() -> dict:
    """Return SolidInvoice integration info for discovery/registry."""
    return {
        "name": "SolidInvoice",
        "repo": "https://github.com/SolidInvoice/SolidInvoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLIDINVOICE_AVAILABLE,
        "load_error": _SOLIDINVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solidinvoice_available",
            "solidinvoice_memory_add",
            "solidinvoice_memory_search",
        ],
    }


__all__ = [
    "is_solidinvoice_available",
    "solidinvoice_memory_add",
    "solidinvoice_memory_search",
    "solidinvoice_get_info",
]

if _SOLIDINVOICE_AVAILABLE:
    _logger.info("SolidInvoice adapter configured")
else:
    _logger.debug("SolidInvoice adapter not configured")
