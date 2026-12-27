"""KDE/ktimetracker integration for OKTIMAS.

KDE/ktimetracker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KDE/ktimetracker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KDE_KTIMETRACKER_URL',)
_KDE_KTIMETRACKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KDE_KTIMETRACKER_ENDPOINT = _val
        break
_KDE_KTIMETRACKER_AVAILABLE = bool(_KDE_KTIMETRACKER_ENDPOINT)
_KDE_KTIMETRACKER_IMPORT_ERROR = None if _KDE_KTIMETRACKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KDE/ktimetracker adapter"
)


_logger = logging.getLogger("oktimas.kde_ktimetracker")


def is_kde_ktimetracker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KDE_KTIMETRACKER_AVAILABLE


def kde_ktimetracker_memory_add(text: str, namespace: str = "kde_ktimetracker") -> str:
    """Store a note in the OKTIMAS memory layer under the KDE/ktimetracker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kde_ktimetracker_memory_search(query: str, namespace: str = "kde_ktimetracker", k: int = 3) -> list:
    """Search OKTIMAS memory for KDE/ktimetracker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kde_ktimetracker_get_info() -> dict:
    """Return KDE/ktimetracker integration info for discovery/registry."""
    return {
        "name": "KDE/ktimetracker",
        "repo": "https://github.com/KDE/ktimetracker",
        "license": "unverified",
        "kind": "adapter",
        "available": _KDE_KTIMETRACKER_AVAILABLE,
        "load_error": _KDE_KTIMETRACKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kde_ktimetracker_available",
            "kde_ktimetracker_memory_add",
            "kde_ktimetracker_memory_search",
        ],
    }


__all__ = [
    "is_kde_ktimetracker_available",
    "kde_ktimetracker_memory_add",
    "kde_ktimetracker_memory_search",
    "kde_ktimetracker_get_info",
]

if _KDE_KTIMETRACKER_AVAILABLE:
    _logger.info("KDE/ktimetracker adapter configured")
else:
    _logger.debug("KDE/ktimetracker adapter not configured")
