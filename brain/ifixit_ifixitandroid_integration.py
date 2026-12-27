"""iFixit/iFixitAndroid integration for OKTIMAS.

iFixit/iFixitAndroid (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iFixit/iFixitAndroid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IFIXIT_IFIXITANDROID_URL',)
_IFIXIT_IFIXITANDROID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IFIXIT_IFIXITANDROID_ENDPOINT = _val
        break
_IFIXIT_IFIXITANDROID_AVAILABLE = bool(_IFIXIT_IFIXITANDROID_ENDPOINT)
_IFIXIT_IFIXITANDROID_IMPORT_ERROR = None if _IFIXIT_IFIXITANDROID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iFixit/iFixitAndroid adapter"
)


_logger = logging.getLogger("oktimas.ifixit_ifixitandroid")


def is_ifixit_ifixitandroid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IFIXIT_IFIXITANDROID_AVAILABLE


def ifixit_ifixitandroid_memory_add(text: str, namespace: str = "ifixit_ifixitandroid") -> str:
    """Store a note in the OKTIMAS memory layer under the iFixit/iFixitAndroid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ifixit_ifixitandroid_memory_search(query: str, namespace: str = "ifixit_ifixitandroid", k: int = 3) -> list:
    """Search OKTIMAS memory for iFixit/iFixitAndroid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ifixit_ifixitandroid_get_info() -> dict:
    """Return iFixit/iFixitAndroid integration info for discovery/registry."""
    return {
        "name": "iFixit/iFixitAndroid",
        "repo": "https://github.com/iFixit/iFixitAndroid",
        "license": "unverified",
        "kind": "adapter",
        "available": _IFIXIT_IFIXITANDROID_AVAILABLE,
        "load_error": _IFIXIT_IFIXITANDROID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ifixit_ifixitandroid_available",
            "ifixit_ifixitandroid_memory_add",
            "ifixit_ifixitandroid_memory_search",
        ],
    }


__all__ = [
    "is_ifixit_ifixitandroid_available",
    "ifixit_ifixitandroid_memory_add",
    "ifixit_ifixitandroid_memory_search",
    "ifixit_ifixitandroid_get_info",
]

if _IFIXIT_IFIXITANDROID_AVAILABLE:
    _logger.info("iFixit/iFixitAndroid adapter configured")
else:
    _logger.debug("iFixit/iFixitAndroid adapter not configured")
