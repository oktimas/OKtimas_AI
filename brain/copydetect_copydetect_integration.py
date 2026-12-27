"""copydetect/copydetect integration for OKTIMAS.

copydetect/copydetect (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/copydetect/copydetect

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COPYDETECT_COPYDETECT_URL',)
_COPYDETECT_COPYDETECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COPYDETECT_COPYDETECT_ENDPOINT = _val
        break
_COPYDETECT_COPYDETECT_AVAILABLE = bool(_COPYDETECT_COPYDETECT_ENDPOINT)
_COPYDETECT_COPYDETECT_IMPORT_ERROR = None if _COPYDETECT_COPYDETECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the copydetect/copydetect adapter"
)


_logger = logging.getLogger("oktimas.copydetect_copydetect")


def is_copydetect_copydetect_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COPYDETECT_COPYDETECT_AVAILABLE


def copydetect_copydetect_memory_add(text: str, namespace: str = "copydetect_copydetect") -> str:
    """Store a note in the OKTIMAS memory layer under the copydetect/copydetect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def copydetect_copydetect_memory_search(query: str, namespace: str = "copydetect_copydetect", k: int = 3) -> list:
    """Search OKTIMAS memory for copydetect/copydetect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def copydetect_copydetect_get_info() -> dict:
    """Return copydetect/copydetect integration info for discovery/registry."""
    return {
        "name": "copydetect/copydetect",
        "repo": "https://github.com/copydetect/copydetect",
        "license": "unverified",
        "kind": "adapter",
        "available": _COPYDETECT_COPYDETECT_AVAILABLE,
        "load_error": _COPYDETECT_COPYDETECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_copydetect_copydetect_available",
            "copydetect_copydetect_memory_add",
            "copydetect_copydetect_memory_search",
        ],
    }


__all__ = [
    "is_copydetect_copydetect_available",
    "copydetect_copydetect_memory_add",
    "copydetect_copydetect_memory_search",
    "copydetect_copydetect_get_info",
]

if _COPYDETECT_COPYDETECT_AVAILABLE:
    _logger.info("copydetect/copydetect adapter configured")
else:
    _logger.debug("copydetect/copydetect adapter not configured")
