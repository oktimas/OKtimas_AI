"""ioos/ioos_qc integration for OKTIMAS.

ioos/ioos_qc (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ioos/ioos_qc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IOOS_IOOS_QC_URL',)
_IOOS_IOOS_QC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IOOS_IOOS_QC_ENDPOINT = _val
        break
_IOOS_IOOS_QC_AVAILABLE = bool(_IOOS_IOOS_QC_ENDPOINT)
_IOOS_IOOS_QC_IMPORT_ERROR = None if _IOOS_IOOS_QC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ioos/ioos_qc adapter"
)


_logger = logging.getLogger("oktimas.ioos_ioos_qc")


def is_ioos_ioos_qc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IOOS_IOOS_QC_AVAILABLE


def ioos_ioos_qc_memory_add(text: str, namespace: str = "ioos_ioos_qc") -> str:
    """Store a note in the OKTIMAS memory layer under the ioos/ioos_qc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ioos_ioos_qc_memory_search(query: str, namespace: str = "ioos_ioos_qc", k: int = 3) -> list:
    """Search OKTIMAS memory for ioos/ioos_qc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ioos_ioos_qc_get_info() -> dict:
    """Return ioos/ioos_qc integration info for discovery/registry."""
    return {
        "name": "ioos/ioos_qc",
        "repo": "https://github.com/ioos/ioos_qc",
        "license": "unverified",
        "kind": "adapter",
        "available": _IOOS_IOOS_QC_AVAILABLE,
        "load_error": _IOOS_IOOS_QC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ioos_ioos_qc_available",
            "ioos_ioos_qc_memory_add",
            "ioos_ioos_qc_memory_search",
        ],
    }


__all__ = [
    "is_ioos_ioos_qc_available",
    "ioos_ioos_qc_memory_add",
    "ioos_ioos_qc_memory_search",
    "ioos_ioos_qc_get_info",
]

if _IOOS_IOOS_QC_AVAILABLE:
    _logger.info("ioos/ioos_qc adapter configured")
else:
    _logger.debug("ioos/ioos_qc adapter not configured")
