"""SyRA integration for OKTIMAS.

SyRA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tim798-art/syra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYRA_URL',)
_SYRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYRA_ENDPOINT = _val
        break
_SYRA_AVAILABLE = bool(_SYRA_ENDPOINT)
_SYRA_IMPORT_ERROR = None if _SYRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SyRA adapter"
)


_logger = logging.getLogger("oktimas.syra")


def is_syra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYRA_AVAILABLE


def syra_memory_add(text: str, namespace: str = "syra") -> str:
    """Store a note in the OKTIMAS memory layer under the SyRA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def syra_memory_search(query: str, namespace: str = "syra", k: int = 3) -> list:
    """Search OKTIMAS memory for SyRA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def syra_get_info() -> dict:
    """Return SyRA integration info for discovery/registry."""
    return {
        "name": "SyRA",
        "repo": "https://github.com/tim798-art/syra",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYRA_AVAILABLE,
        "load_error": _SYRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_syra_available",
            "syra_memory_add",
            "syra_memory_search",
        ],
    }


__all__ = [
    "is_syra_available",
    "syra_memory_add",
    "syra_memory_search",
    "syra_get_info",
]

if _SYRA_AVAILABLE:
    _logger.info("SyRA adapter configured")
else:
    _logger.debug("SyRA adapter not configured")
