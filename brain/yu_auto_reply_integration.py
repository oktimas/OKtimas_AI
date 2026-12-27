"""yu-auto-reply integration for OKTIMAS.

yu-auto-reply (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liyupi/yu-auto-reply

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YU_AUTO_REPLY_URL',)
_YU_AUTO_REPLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YU_AUTO_REPLY_ENDPOINT = _val
        break
_YU_AUTO_REPLY_AVAILABLE = bool(_YU_AUTO_REPLY_ENDPOINT)
_YU_AUTO_REPLY_IMPORT_ERROR = None if _YU_AUTO_REPLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yu-auto-reply adapter"
)


_logger = logging.getLogger("oktimas.yu_auto_reply")


def is_yu_auto_reply_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YU_AUTO_REPLY_AVAILABLE


def yu_auto_reply_memory_add(text: str, namespace: str = "yu_auto_reply") -> str:
    """Store a note in the OKTIMAS memory layer under the yu-auto-reply namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yu_auto_reply_memory_search(query: str, namespace: str = "yu_auto_reply", k: int = 3) -> list:
    """Search OKTIMAS memory for yu-auto-reply notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yu_auto_reply_get_info() -> dict:
    """Return yu-auto-reply integration info for discovery/registry."""
    return {
        "name": "yu-auto-reply",
        "repo": "https://github.com/liyupi/yu-auto-reply",
        "license": "unverified",
        "kind": "adapter",
        "available": _YU_AUTO_REPLY_AVAILABLE,
        "load_error": _YU_AUTO_REPLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yu_auto_reply_available",
            "yu_auto_reply_memory_add",
            "yu_auto_reply_memory_search",
        ],
    }


__all__ = [
    "is_yu_auto_reply_available",
    "yu_auto_reply_memory_add",
    "yu_auto_reply_memory_search",
    "yu_auto_reply_get_info",
]

if _YU_AUTO_REPLY_AVAILABLE:
    _logger.info("yu-auto-reply adapter configured")
else:
    _logger.debug("yu-auto-reply adapter not configured")
