"""KDE/kdenlive integration for OKTIMAS.

KDE/kdenlive (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KDE/kdenlive

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KDE_KDENLIVE_URL',)
_KDE_KDENLIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KDE_KDENLIVE_ENDPOINT = _val
        break
_KDE_KDENLIVE_AVAILABLE = bool(_KDE_KDENLIVE_ENDPOINT)
_KDE_KDENLIVE_IMPORT_ERROR = None if _KDE_KDENLIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KDE/kdenlive adapter"
)


_logger = logging.getLogger("oktimas.kde_kdenlive")


def is_kde_kdenlive_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KDE_KDENLIVE_AVAILABLE


def kde_kdenlive_memory_add(text: str, namespace: str = "kde_kdenlive") -> str:
    """Store a note in the OKTIMAS memory layer under the KDE/kdenlive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kde_kdenlive_memory_search(query: str, namespace: str = "kde_kdenlive", k: int = 3) -> list:
    """Search OKTIMAS memory for KDE/kdenlive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kde_kdenlive_get_info() -> dict:
    """Return KDE/kdenlive integration info for discovery/registry."""
    return {
        "name": "KDE/kdenlive",
        "repo": "https://github.com/KDE/kdenlive",
        "license": "unverified",
        "kind": "adapter",
        "available": _KDE_KDENLIVE_AVAILABLE,
        "load_error": _KDE_KDENLIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kde_kdenlive_available",
            "kde_kdenlive_memory_add",
            "kde_kdenlive_memory_search",
        ],
    }


__all__ = [
    "is_kde_kdenlive_available",
    "kde_kdenlive_memory_add",
    "kde_kdenlive_memory_search",
    "kde_kdenlive_get_info",
]

if _KDE_KDENLIVE_AVAILABLE:
    _logger.info("KDE/kdenlive adapter configured")
else:
    _logger.debug("KDE/kdenlive adapter not configured")
