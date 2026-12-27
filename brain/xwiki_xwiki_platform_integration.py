"""xwiki/xwiki-platform integration for OKTIMAS.

xwiki/xwiki-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xwiki/xwiki-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XWIKI_XWIKI_PLATFORM_URL',)
_XWIKI_XWIKI_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XWIKI_XWIKI_PLATFORM_ENDPOINT = _val
        break
_XWIKI_XWIKI_PLATFORM_AVAILABLE = bool(_XWIKI_XWIKI_PLATFORM_ENDPOINT)
_XWIKI_XWIKI_PLATFORM_IMPORT_ERROR = None if _XWIKI_XWIKI_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xwiki/xwiki-platform adapter"
)


_logger = logging.getLogger("oktimas.xwiki_xwiki_platform")


def is_xwiki_xwiki_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XWIKI_XWIKI_PLATFORM_AVAILABLE


def xwiki_xwiki_platform_memory_add(text: str, namespace: str = "xwiki_xwiki_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the xwiki/xwiki-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xwiki_xwiki_platform_memory_search(query: str, namespace: str = "xwiki_xwiki_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for xwiki/xwiki-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xwiki_xwiki_platform_get_info() -> dict:
    """Return xwiki/xwiki-platform integration info for discovery/registry."""
    return {
        "name": "xwiki/xwiki-platform",
        "repo": "https://github.com/xwiki/xwiki-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _XWIKI_XWIKI_PLATFORM_AVAILABLE,
        "load_error": _XWIKI_XWIKI_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xwiki_xwiki_platform_available",
            "xwiki_xwiki_platform_memory_add",
            "xwiki_xwiki_platform_memory_search",
        ],
    }


__all__ = [
    "is_xwiki_xwiki_platform_available",
    "xwiki_xwiki_platform_memory_add",
    "xwiki_xwiki_platform_memory_search",
    "xwiki_xwiki_platform_get_info",
]

if _XWIKI_XWIKI_PLATFORM_AVAILABLE:
    _logger.info("xwiki/xwiki-platform adapter configured")
else:
    _logger.debug("xwiki/xwiki-platform adapter not configured")
