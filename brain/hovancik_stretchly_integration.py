"""hovancik/stretchly integration for OKTIMAS.

hovancik/stretchly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hovancik/stretchly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOVANCIK_STRETCHLY_URL',)
_HOVANCIK_STRETCHLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOVANCIK_STRETCHLY_ENDPOINT = _val
        break
_HOVANCIK_STRETCHLY_AVAILABLE = bool(_HOVANCIK_STRETCHLY_ENDPOINT)
_HOVANCIK_STRETCHLY_IMPORT_ERROR = None if _HOVANCIK_STRETCHLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hovancik/stretchly adapter"
)


_logger = logging.getLogger("oktimas.hovancik_stretchly")


def is_hovancik_stretchly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOVANCIK_STRETCHLY_AVAILABLE


def hovancik_stretchly_memory_add(text: str, namespace: str = "hovancik_stretchly") -> str:
    """Store a note in the OKTIMAS memory layer under the hovancik/stretchly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hovancik_stretchly_memory_search(query: str, namespace: str = "hovancik_stretchly", k: int = 3) -> list:
    """Search OKTIMAS memory for hovancik/stretchly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hovancik_stretchly_get_info() -> dict:
    """Return hovancik/stretchly integration info for discovery/registry."""
    return {
        "name": "hovancik/stretchly",
        "repo": "https://github.com/hovancik/stretchly",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOVANCIK_STRETCHLY_AVAILABLE,
        "load_error": _HOVANCIK_STRETCHLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hovancik_stretchly_available",
            "hovancik_stretchly_memory_add",
            "hovancik_stretchly_memory_search",
        ],
    }


__all__ = [
    "is_hovancik_stretchly_available",
    "hovancik_stretchly_memory_add",
    "hovancik_stretchly_memory_search",
    "hovancik_stretchly_get_info",
]

if _HOVANCIK_STRETCHLY_AVAILABLE:
    _logger.info("hovancik/stretchly adapter configured")
else:
    _logger.debug("hovancik/stretchly adapter not configured")
