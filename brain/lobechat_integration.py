"""LobeChat integration for OKTIMAS.

LobeChat (unverified) [310] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lobehub/lobehub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOBECHAT_URL',)
_LOBECHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOBECHAT_ENDPOINT = _val
        break
_LOBECHAT_AVAILABLE = bool(_LOBECHAT_ENDPOINT)
_LOBECHAT_IMPORT_ERROR = None if _LOBECHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LobeChat adapter"
)


_logger = logging.getLogger("oktimas.lobechat")


def is_lobechat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOBECHAT_AVAILABLE


def lobechat_memory_add(text: str, namespace: str = "lobechat") -> str:
    """Store a note in the OKTIMAS memory layer under the LobeChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lobechat_memory_search(query: str, namespace: str = "lobechat", k: int = 3) -> list:
    """Search OKTIMAS memory for LobeChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lobechat_get_info() -> dict:
    """Return LobeChat integration info for discovery/registry."""
    return {
        "name": "LobeChat",
        "repo": "https://github.com/lobehub/lobehub",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOBECHAT_AVAILABLE,
        "load_error": _LOBECHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lobechat_available",
            "lobechat_memory_add",
            "lobechat_memory_search",
        ],
    }


__all__ = [
    "is_lobechat_available",
    "lobechat_memory_add",
    "lobechat_memory_search",
    "lobechat_get_info",
]

if _LOBECHAT_AVAILABLE:
    _logger.info("LobeChat adapter configured")
else:
    _logger.debug("LobeChat adapter not configured")
