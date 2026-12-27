"""taOSmd integration for OKTIMAS.

taOSmd (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jaylfc/taosmd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAOSMD_URL',)
_TAOSMD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAOSMD_ENDPOINT = _val
        break
_TAOSMD_AVAILABLE = bool(_TAOSMD_ENDPOINT)
_TAOSMD_IMPORT_ERROR = None if _TAOSMD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the taOSmd adapter"
)


_logger = logging.getLogger("oktimas.taosmd")


def is_taosmd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAOSMD_AVAILABLE


def taosmd_memory_add(text: str, namespace: str = "taosmd") -> str:
    """Store a note in the OKTIMAS memory layer under the taOSmd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taosmd_memory_search(query: str, namespace: str = "taosmd", k: int = 3) -> list:
    """Search OKTIMAS memory for taOSmd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taosmd_get_info() -> dict:
    """Return taOSmd integration info for discovery/registry."""
    return {
        "name": "taOSmd",
        "repo": "https://github.com/jaylfc/taosmd",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAOSMD_AVAILABLE,
        "load_error": _TAOSMD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taosmd_available",
            "taosmd_memory_add",
            "taosmd_memory_search",
        ],
    }


__all__ = [
    "is_taosmd_available",
    "taosmd_memory_add",
    "taosmd_memory_search",
    "taosmd_get_info",
]

if _TAOSMD_AVAILABLE:
    _logger.info("taOSmd adapter configured")
else:
    _logger.debug("taOSmd adapter not configured")
