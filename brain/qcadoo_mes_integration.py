"""qcadoo/mes integration for OKTIMAS.

qcadoo/mes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qcadoo/mes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QCADOO_MES_URL',)
_QCADOO_MES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QCADOO_MES_ENDPOINT = _val
        break
_QCADOO_MES_AVAILABLE = bool(_QCADOO_MES_ENDPOINT)
_QCADOO_MES_IMPORT_ERROR = None if _QCADOO_MES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the qcadoo/mes adapter"
)


_logger = logging.getLogger("oktimas.qcadoo_mes")


def is_qcadoo_mes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QCADOO_MES_AVAILABLE


def qcadoo_mes_memory_add(text: str, namespace: str = "qcadoo_mes") -> str:
    """Store a note in the OKTIMAS memory layer under the qcadoo/mes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qcadoo_mes_memory_search(query: str, namespace: str = "qcadoo_mes", k: int = 3) -> list:
    """Search OKTIMAS memory for qcadoo/mes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qcadoo_mes_get_info() -> dict:
    """Return qcadoo/mes integration info for discovery/registry."""
    return {
        "name": "qcadoo/mes",
        "repo": "https://github.com/qcadoo/mes",
        "license": "unverified",
        "kind": "adapter",
        "available": _QCADOO_MES_AVAILABLE,
        "load_error": _QCADOO_MES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qcadoo_mes_available",
            "qcadoo_mes_memory_add",
            "qcadoo_mes_memory_search",
        ],
    }


__all__ = [
    "is_qcadoo_mes_available",
    "qcadoo_mes_memory_add",
    "qcadoo_mes_memory_search",
    "qcadoo_mes_get_info",
]

if _QCADOO_MES_AVAILABLE:
    _logger.info("qcadoo/mes adapter configured")
else:
    _logger.debug("qcadoo/mes adapter not configured")
