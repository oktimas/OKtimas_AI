"""writefreely/writefreely integration for OKTIMAS.

writefreely/writefreely (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/writefreely/writefreely

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WRITEFREELY_WRITEFREELY_URL',)
_WRITEFREELY_WRITEFREELY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WRITEFREELY_WRITEFREELY_ENDPOINT = _val
        break
_WRITEFREELY_WRITEFREELY_AVAILABLE = bool(_WRITEFREELY_WRITEFREELY_ENDPOINT)
_WRITEFREELY_WRITEFREELY_IMPORT_ERROR = None if _WRITEFREELY_WRITEFREELY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the writefreely/writefreely adapter"
)


_logger = logging.getLogger("oktimas.writefreely_writefreely")


def is_writefreely_writefreely_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WRITEFREELY_WRITEFREELY_AVAILABLE


def writefreely_writefreely_memory_add(text: str, namespace: str = "writefreely_writefreely") -> str:
    """Store a note in the OKTIMAS memory layer under the writefreely/writefreely namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def writefreely_writefreely_memory_search(query: str, namespace: str = "writefreely_writefreely", k: int = 3) -> list:
    """Search OKTIMAS memory for writefreely/writefreely notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def writefreely_writefreely_get_info() -> dict:
    """Return writefreely/writefreely integration info for discovery/registry."""
    return {
        "name": "writefreely/writefreely",
        "repo": "https://github.com/writefreely/writefreely",
        "license": "unverified",
        "kind": "adapter",
        "available": _WRITEFREELY_WRITEFREELY_AVAILABLE,
        "load_error": _WRITEFREELY_WRITEFREELY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_writefreely_writefreely_available",
            "writefreely_writefreely_memory_add",
            "writefreely_writefreely_memory_search",
        ],
    }


__all__ = [
    "is_writefreely_writefreely_available",
    "writefreely_writefreely_memory_add",
    "writefreely_writefreely_memory_search",
    "writefreely_writefreely_get_info",
]

if _WRITEFREELY_WRITEFREELY_AVAILABLE:
    _logger.info("writefreely/writefreely adapter configured")
else:
    _logger.debug("writefreely/writefreely adapter not configured")
