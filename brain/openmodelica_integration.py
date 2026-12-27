"""OpenModelica integration for OKTIMAS.

OpenModelica (unverified) [820] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenModelica/OpenModelica

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENMODELICA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMODELICA_ENDPOINT = _val
        break
_OPENMODELICA_AVAILABLE = bool(_OPENMODELICA_ENDPOINT)
_OPENMODELICA_IMPORT_ERROR = None if _OPENMODELICA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenModelica adapter"
)


_logger = logging.getLogger("oktimas.openmodelica")


def is_openmodelica_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMODELICA_AVAILABLE


def openmodelica_memory_add(text: str, namespace: str = "openmodelica") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenModelica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmodelica_memory_search(query: str, namespace: str = "openmodelica", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenModelica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmodelica_get_info() -> dict:
    """Return OpenModelica integration info for discovery/registry."""
    return {
        "name": "OpenModelica",
        "repo": "https://github.com/OpenModelica/OpenModelica",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMODELICA_AVAILABLE,
        "load_error": _OPENMODELICA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmodelica_available",
            "openmodelica_memory_add",
            "openmodelica_memory_search",
        ],
    }


__all__ = [
    "is_openmodelica_available",
    "openmodelica_memory_add",
    "openmodelica_memory_search",
    "openmodelica_get_info",
]

if _OPENMODELICA_AVAILABLE:
    _logger.info("OpenModelica adapter configured")
else:
    _logger.debug("OpenModelica adapter not configured")
