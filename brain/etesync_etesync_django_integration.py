"""etesync/etesync-django integration for OKTIMAS.

etesync/etesync-django (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/etesync/etesync-django

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ETESYNC_ETESYNC_DJANGO_URL',)
_ETESYNC_ETESYNC_DJANGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ETESYNC_ETESYNC_DJANGO_ENDPOINT = _val
        break
_ETESYNC_ETESYNC_DJANGO_AVAILABLE = bool(_ETESYNC_ETESYNC_DJANGO_ENDPOINT)
_ETESYNC_ETESYNC_DJANGO_IMPORT_ERROR = None if _ETESYNC_ETESYNC_DJANGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the etesync/etesync-django adapter"
)


_logger = logging.getLogger("oktimas.etesync_etesync_django")


def is_etesync_etesync_django_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ETESYNC_ETESYNC_DJANGO_AVAILABLE


def etesync_etesync_django_memory_add(text: str, namespace: str = "etesync_etesync_django") -> str:
    """Store a note in the OKTIMAS memory layer under the etesync/etesync-django namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def etesync_etesync_django_memory_search(query: str, namespace: str = "etesync_etesync_django", k: int = 3) -> list:
    """Search OKTIMAS memory for etesync/etesync-django notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def etesync_etesync_django_get_info() -> dict:
    """Return etesync/etesync-django integration info for discovery/registry."""
    return {
        "name": "etesync/etesync-django",
        "repo": "https://github.com/etesync/etesync-django",
        "license": "unverified",
        "kind": "adapter",
        "available": _ETESYNC_ETESYNC_DJANGO_AVAILABLE,
        "load_error": _ETESYNC_ETESYNC_DJANGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_etesync_etesync_django_available",
            "etesync_etesync_django_memory_add",
            "etesync_etesync_django_memory_search",
        ],
    }


__all__ = [
    "is_etesync_etesync_django_available",
    "etesync_etesync_django_memory_add",
    "etesync_etesync_django_memory_search",
    "etesync_etesync_django_get_info",
]

if _ETESYNC_ETESYNC_DJANGO_AVAILABLE:
    _logger.info("etesync/etesync-django adapter configured")
else:
    _logger.debug("etesync/etesync-django adapter not configured")
