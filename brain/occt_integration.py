"""OpenCASCADE integration for OKTIMAS.

OpenCASCADE (unverified) [880] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Open-Cascade-SAS/OCCT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OCCT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OCCT_ENDPOINT = _val
        break
_OCCT_AVAILABLE = bool(_OCCT_ENDPOINT)
_OCCT_IMPORT_ERROR = None if _OCCT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCASCADE adapter"
)


_logger = logging.getLogger("oktimas.occt")


def is_occt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OCCT_AVAILABLE


def occt_memory_add(text: str, namespace: str = "occt") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCASCADE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def occt_memory_search(query: str, namespace: str = "occt", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCASCADE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def occt_get_info() -> dict:
    """Return OpenCASCADE integration info for discovery/registry."""
    return {
        "name": "OpenCASCADE",
        "repo": "https://github.com/Open-Cascade-SAS/OCCT",
        "license": "unverified",
        "kind": "adapter",
        "available": _OCCT_AVAILABLE,
        "load_error": _OCCT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_occt_available",
            "occt_memory_add",
            "occt_memory_search",
        ],
    }


__all__ = [
    "is_occt_available",
    "occt_memory_add",
    "occt_memory_search",
    "occt_get_info",
]

if _OCCT_AVAILABLE:
    _logger.info("OpenCASCADE adapter configured")
else:
    _logger.debug("OpenCASCADE adapter not configured")
