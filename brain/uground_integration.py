"""UGround integration for OKTIMAS.

UGround (unverified) [9] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OSU-NLP-Group/UGround

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UGROUND_URL',)
_UGROUND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UGROUND_ENDPOINT = _val
        break
_UGROUND_AVAILABLE = bool(_UGROUND_ENDPOINT)
_UGROUND_IMPORT_ERROR = None if _UGROUND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UGround adapter"
)


_logger = logging.getLogger("oktimas.uground")


def is_uground_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UGROUND_AVAILABLE


def uground_memory_add(text: str, namespace: str = "uground") -> str:
    """Store a note in the OKTIMAS memory layer under the UGround namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uground_memory_search(query: str, namespace: str = "uground", k: int = 3) -> list:
    """Search OKTIMAS memory for UGround notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uground_get_info() -> dict:
    """Return UGround integration info for discovery/registry."""
    return {
        "name": "UGround",
        "repo": "https://github.com/OSU-NLP-Group/UGround",
        "license": "unverified",
        "kind": "adapter",
        "available": _UGROUND_AVAILABLE,
        "load_error": _UGROUND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uground_available",
            "uground_memory_add",
            "uground_memory_search",
        ],
    }


__all__ = [
    "is_uground_available",
    "uground_memory_add",
    "uground_memory_search",
    "uground_get_info",
]

if _UGROUND_AVAILABLE:
    _logger.info("UGround adapter configured")
else:
    _logger.debug("UGround adapter not configured")
