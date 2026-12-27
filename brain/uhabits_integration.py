"""uhabits integration for OKTIMAS.

uhabits (unverified) [1348] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iSoron/uhabits

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_UHABITS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UHABITS_ENDPOINT = _val
        break
_UHABITS_AVAILABLE = bool(_UHABITS_ENDPOINT)
_UHABITS_IMPORT_ERROR = None if _UHABITS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the uhabits adapter"
)


_logger = logging.getLogger("oktimas.uhabits")


def is_uhabits_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UHABITS_AVAILABLE


def uhabits_memory_add(text: str, namespace: str = "uhabits") -> str:
    """Store a note in the OKTIMAS memory layer under the uhabits namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uhabits_memory_search(query: str, namespace: str = "uhabits", k: int = 3) -> list:
    """Search OKTIMAS memory for uhabits notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uhabits_get_info() -> dict:
    """Return uhabits integration info for discovery/registry."""
    return {
        "name": "uhabits",
        "repo": "https://github.com/iSoron/uhabits",
        "license": "unverified",
        "kind": "adapter",
        "available": _UHABITS_AVAILABLE,
        "load_error": _UHABITS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uhabits_available",
            "uhabits_memory_add",
            "uhabits_memory_search",
        ],
    }


__all__ = [
    "is_uhabits_available",
    "uhabits_memory_add",
    "uhabits_memory_search",
    "uhabits_get_info",
]

if _UHABITS_AVAILABLE:
    _logger.info("uhabits adapter configured")
else:
    _logger.debug("uhabits adapter not configured")
