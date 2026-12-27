"""OpenELIS Global integration for OKTIMAS.

OpenELIS Global (unverified) [948] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DIGI-UW/OpenELIS-Global-2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENELIS_GLOBAL_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENELIS_GLOBAL_2_ENDPOINT = _val
        break
_OPENELIS_GLOBAL_2_AVAILABLE = bool(_OPENELIS_GLOBAL_2_ENDPOINT)
_OPENELIS_GLOBAL_2_IMPORT_ERROR = None if _OPENELIS_GLOBAL_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenELIS Global adapter"
)


_logger = logging.getLogger("oktimas.openelis_global_2")


def is_openelis_global_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENELIS_GLOBAL_2_AVAILABLE


def openelis_global_2_memory_add(text: str, namespace: str = "openelis_global_2") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenELIS Global namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openelis_global_2_memory_search(query: str, namespace: str = "openelis_global_2", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenELIS Global notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openelis_global_2_get_info() -> dict:
    """Return OpenELIS Global integration info for discovery/registry."""
    return {
        "name": "OpenELIS Global",
        "repo": "https://github.com/DIGI-UW/OpenELIS-Global-2",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENELIS_GLOBAL_2_AVAILABLE,
        "load_error": _OPENELIS_GLOBAL_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openelis_global_2_available",
            "openelis_global_2_memory_add",
            "openelis_global_2_memory_search",
        ],
    }


__all__ = [
    "is_openelis_global_2_available",
    "openelis_global_2_memory_add",
    "openelis_global_2_memory_search",
    "openelis_global_2_get_info",
]

if _OPENELIS_GLOBAL_2_AVAILABLE:
    _logger.info("OpenELIS Global adapter configured")
else:
    _logger.debug("OpenELIS Global adapter not configured")
