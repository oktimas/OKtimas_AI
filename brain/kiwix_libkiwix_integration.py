"""kiwix/libkiwix integration for OKTIMAS.

kiwix/libkiwix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kiwix/libkiwix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KIWIX_LIBKIWIX_URL',)
_KIWIX_LIBKIWIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KIWIX_LIBKIWIX_ENDPOINT = _val
        break
_KIWIX_LIBKIWIX_AVAILABLE = bool(_KIWIX_LIBKIWIX_ENDPOINT)
_KIWIX_LIBKIWIX_IMPORT_ERROR = None if _KIWIX_LIBKIWIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kiwix/libkiwix adapter"
)


_logger = logging.getLogger("oktimas.kiwix_libkiwix")


def is_kiwix_libkiwix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KIWIX_LIBKIWIX_AVAILABLE


def kiwix_libkiwix_memory_add(text: str, namespace: str = "kiwix_libkiwix") -> str:
    """Store a note in the OKTIMAS memory layer under the kiwix/libkiwix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kiwix_libkiwix_memory_search(query: str, namespace: str = "kiwix_libkiwix", k: int = 3) -> list:
    """Search OKTIMAS memory for kiwix/libkiwix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kiwix_libkiwix_get_info() -> dict:
    """Return kiwix/libkiwix integration info for discovery/registry."""
    return {
        "name": "kiwix/libkiwix",
        "repo": "https://github.com/kiwix/libkiwix",
        "license": "unverified",
        "kind": "adapter",
        "available": _KIWIX_LIBKIWIX_AVAILABLE,
        "load_error": _KIWIX_LIBKIWIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kiwix_libkiwix_available",
            "kiwix_libkiwix_memory_add",
            "kiwix_libkiwix_memory_search",
        ],
    }


__all__ = [
    "is_kiwix_libkiwix_available",
    "kiwix_libkiwix_memory_add",
    "kiwix_libkiwix_memory_search",
    "kiwix_libkiwix_get_info",
]

if _KIWIX_LIBKIWIX_AVAILABLE:
    _logger.info("kiwix/libkiwix adapter configured")
else:
    _logger.debug("kiwix/libkiwix adapter not configured")
