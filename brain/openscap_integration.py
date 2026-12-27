"""OpenSCAP integration for OKTIMAS.

Compliance scanning via oscap binary.
https://github.com/OpenSCAP/openscap

License: LGPL-2.1. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSCAP_BIN',)
_OPENSCAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSCAP_ENDPOINT = _val
        break
_OPENSCAP_AVAILABLE = bool(_OPENSCAP_ENDPOINT)
_OPENSCAP_IMPORT_ERROR = None if _OPENSCAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSCAP adapter"
)


_logger = logging.getLogger("oktimas.openscap")


def is_openscap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSCAP_AVAILABLE


def openscap_memory_add(text: str, namespace: str = "openscap") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSCAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openscap_memory_search(query: str, namespace: str = "openscap", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSCAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openscap_get_info() -> dict:
    """Return OpenSCAP integration info for discovery/registry."""
    return {
        "name": "OpenSCAP",
        "repo": "https://github.com/OpenSCAP/openscap",
        "license": "LGPL-2.1",
        "kind": "adapter",
        "available": _OPENSCAP_AVAILABLE,
        "load_error": _OPENSCAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openscap_available",
            "openscap_memory_add",
            "openscap_memory_search",
        ],
    }


__all__ = [
    "is_openscap_available",
    "openscap_memory_add",
    "openscap_memory_search",
    "openscap_get_info",
]

if _OPENSCAP_AVAILABLE:
    _logger.info("OpenSCAP adapter configured")
else:
    _logger.debug("OpenSCAP adapter not configured")
