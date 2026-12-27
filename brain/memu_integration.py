"""MemU integration for OKTIMAS.

MemU (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nevamind-ai/memu

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMU_URL',)
_MEMU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMU_ENDPOINT = _val
        break
_MEMU_AVAILABLE = bool(_MEMU_ENDPOINT)
_MEMU_IMPORT_ERROR = None if _MEMU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MemU adapter"
)


_logger = logging.getLogger("oktimas.memu")


def is_memu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMU_AVAILABLE


def memu_memory_add(text: str, namespace: str = "memu") -> str:
    """Store a note in the OKTIMAS memory layer under the MemU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memu_memory_search(query: str, namespace: str = "memu", k: int = 3) -> list:
    """Search OKTIMAS memory for MemU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memu_get_info() -> dict:
    """Return MemU integration info for discovery/registry."""
    return {
        "name": "MemU",
        "repo": "https://github.com/nevamind-ai/memu",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEMU_AVAILABLE,
        "load_error": _MEMU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memu_available",
            "memu_memory_add",
            "memu_memory_search",
        ],
    }


__all__ = [
    "is_memu_available",
    "memu_memory_add",
    "memu_memory_search",
    "memu_get_info",
]

if _MEMU_AVAILABLE:
    _logger.info("MemU adapter configured")
else:
    _logger.debug("MemU adapter not configured")
