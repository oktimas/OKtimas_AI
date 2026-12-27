"""OpenEMR integration for OKTIMAS.

OpenEMR (unverified) [947] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openemr/openemr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENEMR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEMR_ENDPOINT = _val
        break
_OPENEMR_AVAILABLE = bool(_OPENEMR_ENDPOINT)
_OPENEMR_IMPORT_ERROR = None if _OPENEMR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenEMR adapter"
)


_logger = logging.getLogger("oktimas.openemr")


def is_openemr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEMR_AVAILABLE


def openemr_memory_add(text: str, namespace: str = "openemr") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenEMR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openemr_memory_search(query: str, namespace: str = "openemr", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenEMR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openemr_get_info() -> dict:
    """Return OpenEMR integration info for discovery/registry."""
    return {
        "name": "OpenEMR",
        "repo": "https://github.com/openemr/openemr",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEMR_AVAILABLE,
        "load_error": _OPENEMR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openemr_available",
            "openemr_memory_add",
            "openemr_memory_search",
        ],
    }


__all__ = [
    "is_openemr_available",
    "openemr_memory_add",
    "openemr_memory_search",
    "openemr_get_info",
]

if _OPENEMR_AVAILABLE:
    _logger.info("OpenEMR adapter configured")
else:
    _logger.debug("OpenEMR adapter not configured")
