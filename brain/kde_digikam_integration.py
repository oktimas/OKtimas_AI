"""KDE/digikam integration for OKTIMAS.

KDE/digikam (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/KDE/digikam

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KDE_DIGIKAM_URL',)
_KDE_DIGIKAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KDE_DIGIKAM_ENDPOINT = _val
        break
_KDE_DIGIKAM_AVAILABLE = bool(_KDE_DIGIKAM_ENDPOINT)
_KDE_DIGIKAM_IMPORT_ERROR = None if _KDE_DIGIKAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KDE/digikam adapter"
)


_logger = logging.getLogger("oktimas.kde_digikam")


def is_kde_digikam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KDE_DIGIKAM_AVAILABLE


def kde_digikam_memory_add(text: str, namespace: str = "kde_digikam") -> str:
    """Store a note in the OKTIMAS memory layer under the KDE/digikam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kde_digikam_memory_search(query: str, namespace: str = "kde_digikam", k: int = 3) -> list:
    """Search OKTIMAS memory for KDE/digikam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kde_digikam_get_info() -> dict:
    """Return KDE/digikam integration info for discovery/registry."""
    return {
        "name": "KDE/digikam",
        "repo": "https://github.com/KDE/digikam",
        "license": "unverified",
        "kind": "adapter",
        "available": _KDE_DIGIKAM_AVAILABLE,
        "load_error": _KDE_DIGIKAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kde_digikam_available",
            "kde_digikam_memory_add",
            "kde_digikam_memory_search",
        ],
    }


__all__ = [
    "is_kde_digikam_available",
    "kde_digikam_memory_add",
    "kde_digikam_memory_search",
    "kde_digikam_get_info",
]

if _KDE_DIGIKAM_AVAILABLE:
    _logger.info("KDE/digikam adapter configured")
else:
    _logger.debug("KDE/digikam adapter not configured")
