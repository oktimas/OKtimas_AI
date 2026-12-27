"""OpenSCAD integration for OKTIMAS.

OpenSCAD (unverified) [877] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openscad/openscad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSCAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSCAD_ENDPOINT = _val
        break
_OPENSCAD_AVAILABLE = bool(_OPENSCAD_ENDPOINT)
_OPENSCAD_IMPORT_ERROR = None if _OPENSCAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSCAD adapter"
)


_logger = logging.getLogger("oktimas.openscad")


def is_openscad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSCAD_AVAILABLE


def openscad_memory_add(text: str, namespace: str = "openscad") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSCAD namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openscad_memory_search(query: str, namespace: str = "openscad", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSCAD notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openscad_get_info() -> dict:
    """Return OpenSCAD integration info for discovery/registry."""
    return {
        "name": "OpenSCAD",
        "repo": "https://github.com/openscad/openscad",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSCAD_AVAILABLE,
        "load_error": _OPENSCAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openscad_available",
            "openscad_memory_add",
            "openscad_memory_search",
        ],
    }


__all__ = [
    "is_openscad_available",
    "openscad_memory_add",
    "openscad_memory_search",
    "openscad_get_info",
]

if _OPENSCAD_AVAILABLE:
    _logger.info("OpenSCAD adapter configured")
else:
    _logger.debug("OpenSCAD adapter not configured")
