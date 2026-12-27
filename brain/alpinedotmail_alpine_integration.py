"""AlpineDotMail/alpine integration for OKTIMAS.

AlpineDotMail/alpine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AlpineDotMail/alpine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALPINEDOTMAIL_ALPINE_URL',)
_ALPINEDOTMAIL_ALPINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALPINEDOTMAIL_ALPINE_ENDPOINT = _val
        break
_ALPINEDOTMAIL_ALPINE_AVAILABLE = bool(_ALPINEDOTMAIL_ALPINE_ENDPOINT)
_ALPINEDOTMAIL_ALPINE_IMPORT_ERROR = None if _ALPINEDOTMAIL_ALPINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AlpineDotMail/alpine adapter"
)


_logger = logging.getLogger("oktimas.alpinedotmail_alpine")


def is_alpinedotmail_alpine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALPINEDOTMAIL_ALPINE_AVAILABLE


def alpinedotmail_alpine_memory_add(text: str, namespace: str = "alpinedotmail_alpine") -> str:
    """Store a note in the OKTIMAS memory layer under the AlpineDotMail/alpine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alpinedotmail_alpine_memory_search(query: str, namespace: str = "alpinedotmail_alpine", k: int = 3) -> list:
    """Search OKTIMAS memory for AlpineDotMail/alpine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alpinedotmail_alpine_get_info() -> dict:
    """Return AlpineDotMail/alpine integration info for discovery/registry."""
    return {
        "name": "AlpineDotMail/alpine",
        "repo": "https://github.com/AlpineDotMail/alpine",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALPINEDOTMAIL_ALPINE_AVAILABLE,
        "load_error": _ALPINEDOTMAIL_ALPINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alpinedotmail_alpine_available",
            "alpinedotmail_alpine_memory_add",
            "alpinedotmail_alpine_memory_search",
        ],
    }


__all__ = [
    "is_alpinedotmail_alpine_available",
    "alpinedotmail_alpine_memory_add",
    "alpinedotmail_alpine_memory_search",
    "alpinedotmail_alpine_get_info",
]

if _ALPINEDOTMAIL_ALPINE_AVAILABLE:
    _logger.info("AlpineDotMail/alpine adapter configured")
else:
    _logger.debug("AlpineDotMail/alpine adapter not configured")
