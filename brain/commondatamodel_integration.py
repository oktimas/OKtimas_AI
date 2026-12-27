"""OMOP Common Data Model integration for OKTIMAS.

OMOP Common Data Model (unverified) [958] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OHDSI/CommonDataModel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COMMONDATAMODEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMMONDATAMODEL_ENDPOINT = _val
        break
_COMMONDATAMODEL_AVAILABLE = bool(_COMMONDATAMODEL_ENDPOINT)
_COMMONDATAMODEL_IMPORT_ERROR = None if _COMMONDATAMODEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OMOP Common Data Model adapter"
)


_logger = logging.getLogger("oktimas.commondatamodel")


def is_commondatamodel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMMONDATAMODEL_AVAILABLE


def commondatamodel_memory_add(text: str, namespace: str = "commondatamodel") -> str:
    """Store a note in the OKTIMAS memory layer under the OMOP Common Data Model namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def commondatamodel_memory_search(query: str, namespace: str = "commondatamodel", k: int = 3) -> list:
    """Search OKTIMAS memory for OMOP Common Data Model notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def commondatamodel_get_info() -> dict:
    """Return OMOP Common Data Model integration info for discovery/registry."""
    return {
        "name": "OMOP Common Data Model",
        "repo": "https://github.com/OHDSI/CommonDataModel",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMMONDATAMODEL_AVAILABLE,
        "load_error": _COMMONDATAMODEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_commondatamodel_available",
            "commondatamodel_memory_add",
            "commondatamodel_memory_search",
        ],
    }


__all__ = [
    "is_commondatamodel_available",
    "commondatamodel_memory_add",
    "commondatamodel_memory_search",
    "commondatamodel_get_info",
]

if _COMMONDATAMODEL_AVAILABLE:
    _logger.info("OMOP Common Data Model adapter configured")
else:
    _logger.debug("OMOP Common Data Model adapter not configured")
