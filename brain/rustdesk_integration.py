"""RustDesk integration for OKTIMAS.

RustDesk (unverified) [60] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rustdesk/rustdesk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUSTDESK_URL',)
_RUSTDESK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUSTDESK_ENDPOINT = _val
        break
_RUSTDESK_AVAILABLE = bool(_RUSTDESK_ENDPOINT)
_RUSTDESK_IMPORT_ERROR = None if _RUSTDESK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RustDesk adapter"
)


_logger = logging.getLogger("oktimas.rustdesk")


def is_rustdesk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUSTDESK_AVAILABLE


def rustdesk_memory_add(text: str, namespace: str = "rustdesk") -> str:
    """Store a note in the OKTIMAS memory layer under the RustDesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rustdesk_memory_search(query: str, namespace: str = "rustdesk", k: int = 3) -> list:
    """Search OKTIMAS memory for RustDesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rustdesk_get_info() -> dict:
    """Return RustDesk integration info for discovery/registry."""
    return {
        "name": "RustDesk",
        "repo": "https://github.com/rustdesk/rustdesk",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUSTDESK_AVAILABLE,
        "load_error": _RUSTDESK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rustdesk_available",
            "rustdesk_memory_add",
            "rustdesk_memory_search",
        ],
    }


__all__ = [
    "is_rustdesk_available",
    "rustdesk_memory_add",
    "rustdesk_memory_search",
    "rustdesk_get_info",
]

if _RUSTDESK_AVAILABLE:
    _logger.info("RustDesk adapter configured")
else:
    _logger.debug("RustDesk adapter not configured")
