"""wtf integration for OKTIMAS.

wtf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wtfutil/wtf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WTF_URL',)
_WTF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WTF_ENDPOINT = _val
        break
_WTF_AVAILABLE = bool(_WTF_ENDPOINT)
_WTF_IMPORT_ERROR = None if _WTF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wtf adapter"
)


_logger = logging.getLogger("oktimas.wtf")


def is_wtf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WTF_AVAILABLE


def wtf_memory_add(text: str, namespace: str = "wtf") -> str:
    """Store a note in the OKTIMAS memory layer under the wtf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wtf_memory_search(query: str, namespace: str = "wtf", k: int = 3) -> list:
    """Search OKTIMAS memory for wtf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wtf_get_info() -> dict:
    """Return wtf integration info for discovery/registry."""
    return {
        "name": "wtf",
        "repo": "https://github.com/wtfutil/wtf",
        "license": "unverified",
        "kind": "adapter",
        "available": _WTF_AVAILABLE,
        "load_error": _WTF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wtf_available",
            "wtf_memory_add",
            "wtf_memory_search",
        ],
    }


__all__ = [
    "is_wtf_available",
    "wtf_memory_add",
    "wtf_memory_search",
    "wtf_get_info",
]

if _WTF_AVAILABLE:
    _logger.info("wtf adapter configured")
else:
    _logger.debug("wtf adapter not configured")
