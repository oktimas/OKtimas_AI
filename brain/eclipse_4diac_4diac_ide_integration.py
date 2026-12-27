"""eclipse-4diac/4diac-ide integration for OKTIMAS.

eclipse-4diac/4diac-ide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-4diac/4diac-ide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECLIPSE_4DIAC_4DIAC_IDE_URL',)
_ECLIPSE_4DIAC_4DIAC_IDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECLIPSE_4DIAC_4DIAC_IDE_ENDPOINT = _val
        break
_ECLIPSE_4DIAC_4DIAC_IDE_AVAILABLE = bool(_ECLIPSE_4DIAC_4DIAC_IDE_ENDPOINT)
_ECLIPSE_4DIAC_4DIAC_IDE_IMPORT_ERROR = None if _ECLIPSE_4DIAC_4DIAC_IDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eclipse-4diac/4diac-ide adapter"
)


_logger = logging.getLogger("oktimas.eclipse_4diac_4diac_ide")


def is_eclipse_4diac_4diac_ide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECLIPSE_4DIAC_4DIAC_IDE_AVAILABLE


def eclipse_4diac_4diac_ide_memory_add(text: str, namespace: str = "eclipse_4diac_4diac_ide") -> str:
    """Store a note in the OKTIMAS memory layer under the eclipse-4diac/4diac-ide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eclipse_4diac_4diac_ide_memory_search(query: str, namespace: str = "eclipse_4diac_4diac_ide", k: int = 3) -> list:
    """Search OKTIMAS memory for eclipse-4diac/4diac-ide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eclipse_4diac_4diac_ide_get_info() -> dict:
    """Return eclipse-4diac/4diac-ide integration info for discovery/registry."""
    return {
        "name": "eclipse-4diac/4diac-ide",
        "repo": "https://github.com/eclipse-4diac/4diac-ide",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECLIPSE_4DIAC_4DIAC_IDE_AVAILABLE,
        "load_error": _ECLIPSE_4DIAC_4DIAC_IDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eclipse_4diac_4diac_ide_available",
            "eclipse_4diac_4diac_ide_memory_add",
            "eclipse_4diac_4diac_ide_memory_search",
        ],
    }


__all__ = [
    "is_eclipse_4diac_4diac_ide_available",
    "eclipse_4diac_4diac_ide_memory_add",
    "eclipse_4diac_4diac_ide_memory_search",
    "eclipse_4diac_4diac_ide_get_info",
]

if _ECLIPSE_4DIAC_4DIAC_IDE_AVAILABLE:
    _logger.info("eclipse-4diac/4diac-ide adapter configured")
else:
    _logger.debug("eclipse-4diac/4diac-ide adapter not configured")
