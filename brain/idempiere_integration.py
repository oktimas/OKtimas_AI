"""iDempiere integration for OKTIMAS.

iDempiere (unverified) [570] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/idempiere/idempiere

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_IDEMPIERE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IDEMPIERE_ENDPOINT = _val
        break
_IDEMPIERE_AVAILABLE = bool(_IDEMPIERE_ENDPOINT)
_IDEMPIERE_IMPORT_ERROR = None if _IDEMPIERE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iDempiere adapter"
)


_logger = logging.getLogger("oktimas.idempiere")


def is_idempiere_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IDEMPIERE_AVAILABLE


def idempiere_memory_add(text: str, namespace: str = "idempiere") -> str:
    """Store a note in the OKTIMAS memory layer under the iDempiere namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def idempiere_memory_search(query: str, namespace: str = "idempiere", k: int = 3) -> list:
    """Search OKTIMAS memory for iDempiere notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def idempiere_get_info() -> dict:
    """Return iDempiere integration info for discovery/registry."""
    return {
        "name": "iDempiere",
        "repo": "https://github.com/idempiere/idempiere",
        "license": "unverified",
        "kind": "adapter",
        "available": _IDEMPIERE_AVAILABLE,
        "load_error": _IDEMPIERE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_idempiere_available",
            "idempiere_memory_add",
            "idempiere_memory_search",
        ],
    }


__all__ = [
    "is_idempiere_available",
    "idempiere_memory_add",
    "idempiere_memory_search",
    "idempiere_get_info",
]

if _IDEMPIERE_AVAILABLE:
    _logger.info("iDempiere adapter configured")
else:
    _logger.debug("iDempiere adapter not configured")
