"""PyFR/PyFR integration for OKTIMAS.

PyFR/PyFR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PyFR/PyFR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYFR_PYFR_URL',)
_PYFR_PYFR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYFR_PYFR_ENDPOINT = _val
        break
_PYFR_PYFR_AVAILABLE = bool(_PYFR_PYFR_ENDPOINT)
_PYFR_PYFR_IMPORT_ERROR = None if _PYFR_PYFR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PyFR/PyFR adapter"
)


_logger = logging.getLogger("oktimas.pyfr_pyfr")


def is_pyfr_pyfr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYFR_PYFR_AVAILABLE


def pyfr_pyfr_memory_add(text: str, namespace: str = "pyfr_pyfr") -> str:
    """Store a note in the OKTIMAS memory layer under the PyFR/PyFR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyfr_pyfr_memory_search(query: str, namespace: str = "pyfr_pyfr", k: int = 3) -> list:
    """Search OKTIMAS memory for PyFR/PyFR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyfr_pyfr_get_info() -> dict:
    """Return PyFR/PyFR integration info for discovery/registry."""
    return {
        "name": "PyFR/PyFR",
        "repo": "https://github.com/PyFR/PyFR",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYFR_PYFR_AVAILABLE,
        "load_error": _PYFR_PYFR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyfr_pyfr_available",
            "pyfr_pyfr_memory_add",
            "pyfr_pyfr_memory_search",
        ],
    }


__all__ = [
    "is_pyfr_pyfr_available",
    "pyfr_pyfr_memory_add",
    "pyfr_pyfr_memory_search",
    "pyfr_pyfr_get_info",
]

if _PYFR_PYFR_AVAILABLE:
    _logger.info("PyFR/PyFR adapter configured")
else:
    _logger.debug("PyFR/PyFR adapter not configured")
