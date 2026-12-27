"""MolSSI/QCEngine integration for OKTIMAS.

MolSSI/QCEngine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MolSSI/QCEngine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLSSI_QCENGINE_URL',)
_MOLSSI_QCENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLSSI_QCENGINE_ENDPOINT = _val
        break
_MOLSSI_QCENGINE_AVAILABLE = bool(_MOLSSI_QCENGINE_ENDPOINT)
_MOLSSI_QCENGINE_IMPORT_ERROR = None if _MOLSSI_QCENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MolSSI/QCEngine adapter"
)


_logger = logging.getLogger("oktimas.molssi_qcengine")


def is_molssi_qcengine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLSSI_QCENGINE_AVAILABLE


def molssi_qcengine_memory_add(text: str, namespace: str = "molssi_qcengine") -> str:
    """Store a note in the OKTIMAS memory layer under the MolSSI/QCEngine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def molssi_qcengine_memory_search(query: str, namespace: str = "molssi_qcengine", k: int = 3) -> list:
    """Search OKTIMAS memory for MolSSI/QCEngine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def molssi_qcengine_get_info() -> dict:
    """Return MolSSI/QCEngine integration info for discovery/registry."""
    return {
        "name": "MolSSI/QCEngine",
        "repo": "https://github.com/MolSSI/QCEngine",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLSSI_QCENGINE_AVAILABLE,
        "load_error": _MOLSSI_QCENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_molssi_qcengine_available",
            "molssi_qcengine_memory_add",
            "molssi_qcengine_memory_search",
        ],
    }


__all__ = [
    "is_molssi_qcengine_available",
    "molssi_qcengine_memory_add",
    "molssi_qcengine_memory_search",
    "molssi_qcengine_get_info",
]

if _MOLSSI_QCENGINE_AVAILABLE:
    _logger.info("MolSSI/QCEngine adapter configured")
else:
    _logger.debug("MolSSI/QCEngine adapter not configured")
