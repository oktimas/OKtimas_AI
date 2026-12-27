"""exiftool/exiftool integration for OKTIMAS.

exiftool/exiftool (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/exiftool/exiftool

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXIFTOOL_EXIFTOOL_URL',)
_EXIFTOOL_EXIFTOOL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXIFTOOL_EXIFTOOL_ENDPOINT = _val
        break
_EXIFTOOL_EXIFTOOL_AVAILABLE = bool(_EXIFTOOL_EXIFTOOL_ENDPOINT)
_EXIFTOOL_EXIFTOOL_IMPORT_ERROR = None if _EXIFTOOL_EXIFTOOL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the exiftool/exiftool adapter"
)


_logger = logging.getLogger("oktimas.exiftool_exiftool")


def is_exiftool_exiftool_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXIFTOOL_EXIFTOOL_AVAILABLE


def exiftool_exiftool_memory_add(text: str, namespace: str = "exiftool_exiftool") -> str:
    """Store a note in the OKTIMAS memory layer under the exiftool/exiftool namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exiftool_exiftool_memory_search(query: str, namespace: str = "exiftool_exiftool", k: int = 3) -> list:
    """Search OKTIMAS memory for exiftool/exiftool notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exiftool_exiftool_get_info() -> dict:
    """Return exiftool/exiftool integration info for discovery/registry."""
    return {
        "name": "exiftool/exiftool",
        "repo": "https://github.com/exiftool/exiftool",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXIFTOOL_EXIFTOOL_AVAILABLE,
        "load_error": _EXIFTOOL_EXIFTOOL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exiftool_exiftool_available",
            "exiftool_exiftool_memory_add",
            "exiftool_exiftool_memory_search",
        ],
    }


__all__ = [
    "is_exiftool_exiftool_available",
    "exiftool_exiftool_memory_add",
    "exiftool_exiftool_memory_search",
    "exiftool_exiftool_get_info",
]

if _EXIFTOOL_EXIFTOOL_AVAILABLE:
    _logger.info("exiftool/exiftool adapter configured")
else:
    _logger.debug("exiftool/exiftool adapter not configured")
