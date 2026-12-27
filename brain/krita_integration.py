"""krita integration for OKTIMAS.

krita (unverified) [1419] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KDE/krita

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KRITA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRITA_ENDPOINT = _val
        break
_KRITA_AVAILABLE = bool(_KRITA_ENDPOINT)
_KRITA_IMPORT_ERROR = None if _KRITA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the krita adapter"
)


_logger = logging.getLogger("oktimas.krita")


def is_krita_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRITA_AVAILABLE


def krita_memory_add(text: str, namespace: str = "krita") -> str:
    """Store a note in the OKTIMAS memory layer under the krita namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def krita_memory_search(query: str, namespace: str = "krita", k: int = 3) -> list:
    """Search OKTIMAS memory for krita notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def krita_get_info() -> dict:
    """Return krita integration info for discovery/registry."""
    return {
        "name": "krita",
        "repo": "https://github.com/KDE/krita",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRITA_AVAILABLE,
        "load_error": _KRITA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_krita_available",
            "krita_memory_add",
            "krita_memory_search",
        ],
    }


__all__ = [
    "is_krita_available",
    "krita_memory_add",
    "krita_memory_search",
    "krita_get_info",
]

if _KRITA_AVAILABLE:
    _logger.info("krita adapter configured")
else:
    _logger.debug("krita adapter not configured")
