"""TypeChat integration for OKTIMAS.

TypeChat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/typechat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TYPECHAT_URL',)
_TYPECHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPECHAT_ENDPOINT = _val
        break
_TYPECHAT_AVAILABLE = bool(_TYPECHAT_ENDPOINT)
_TYPECHAT_IMPORT_ERROR = None if _TYPECHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TypeChat adapter"
)


_logger = logging.getLogger("oktimas.typechat")


def is_typechat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPECHAT_AVAILABLE


def typechat_memory_add(text: str, namespace: str = "typechat") -> str:
    """Store a note in the OKTIMAS memory layer under the TypeChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typechat_memory_search(query: str, namespace: str = "typechat", k: int = 3) -> list:
    """Search OKTIMAS memory for TypeChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typechat_get_info() -> dict:
    """Return TypeChat integration info for discovery/registry."""
    return {
        "name": "TypeChat",
        "repo": "https://github.com/microsoft/typechat",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPECHAT_AVAILABLE,
        "load_error": _TYPECHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typechat_available",
            "typechat_memory_add",
            "typechat_memory_search",
        ],
    }


__all__ = [
    "is_typechat_available",
    "typechat_memory_add",
    "typechat_memory_search",
    "typechat_get_info",
]

if _TYPECHAT_AVAILABLE:
    _logger.info("TypeChat adapter configured")
else:
    _logger.debug("TypeChat adapter not configured")
