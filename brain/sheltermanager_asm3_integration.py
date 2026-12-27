"""sheltermanager/asm3 integration for OKTIMAS.

sheltermanager/asm3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sheltermanager/asm3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHELTERMANAGER_ASM3_URL',)
_SHELTERMANAGER_ASM3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHELTERMANAGER_ASM3_ENDPOINT = _val
        break
_SHELTERMANAGER_ASM3_AVAILABLE = bool(_SHELTERMANAGER_ASM3_ENDPOINT)
_SHELTERMANAGER_ASM3_IMPORT_ERROR = None if _SHELTERMANAGER_ASM3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sheltermanager/asm3 adapter"
)


_logger = logging.getLogger("oktimas.sheltermanager_asm3")


def is_sheltermanager_asm3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHELTERMANAGER_ASM3_AVAILABLE


def sheltermanager_asm3_memory_add(text: str, namespace: str = "sheltermanager_asm3") -> str:
    """Store a note in the OKTIMAS memory layer under the sheltermanager/asm3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sheltermanager_asm3_memory_search(query: str, namespace: str = "sheltermanager_asm3", k: int = 3) -> list:
    """Search OKTIMAS memory for sheltermanager/asm3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sheltermanager_asm3_get_info() -> dict:
    """Return sheltermanager/asm3 integration info for discovery/registry."""
    return {
        "name": "sheltermanager/asm3",
        "repo": "https://github.com/sheltermanager/asm3",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHELTERMANAGER_ASM3_AVAILABLE,
        "load_error": _SHELTERMANAGER_ASM3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sheltermanager_asm3_available",
            "sheltermanager_asm3_memory_add",
            "sheltermanager_asm3_memory_search",
        ],
    }


__all__ = [
    "is_sheltermanager_asm3_available",
    "sheltermanager_asm3_memory_add",
    "sheltermanager_asm3_memory_search",
    "sheltermanager_asm3_get_info",
]

if _SHELTERMANAGER_ASM3_AVAILABLE:
    _logger.info("sheltermanager/asm3 adapter configured")
else:
    _logger.debug("sheltermanager/asm3 adapter not configured")
