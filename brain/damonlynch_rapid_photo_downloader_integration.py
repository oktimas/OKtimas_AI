"""damonlynch/rapid-photo-downloader integration for OKTIMAS.

damonlynch/rapid-photo-downloader (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/damonlynch/rapid-photo-downloader

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_URL',)
_DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_ENDPOINT = _val
        break
_DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_AVAILABLE = bool(_DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_ENDPOINT)
_DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_IMPORT_ERROR = None if _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the damonlynch/rapid-photo-downloader adapter"
)


_logger = logging.getLogger("oktimas.damonlynch_rapid_photo_downloader")


def is_damonlynch_rapid_photo_downloader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_AVAILABLE


def damonlynch_rapid_photo_downloader_memory_add(text: str, namespace: str = "damonlynch_rapid_photo_downloader") -> str:
    """Store a note in the OKTIMAS memory layer under the damonlynch/rapid-photo-downloader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def damonlynch_rapid_photo_downloader_memory_search(query: str, namespace: str = "damonlynch_rapid_photo_downloader", k: int = 3) -> list:
    """Search OKTIMAS memory for damonlynch/rapid-photo-downloader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def damonlynch_rapid_photo_downloader_get_info() -> dict:
    """Return damonlynch/rapid-photo-downloader integration info for discovery/registry."""
    return {
        "name": "damonlynch/rapid-photo-downloader",
        "repo": "https://github.com/damonlynch/rapid-photo-downloader",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_AVAILABLE,
        "load_error": _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_damonlynch_rapid_photo_downloader_available",
            "damonlynch_rapid_photo_downloader_memory_add",
            "damonlynch_rapid_photo_downloader_memory_search",
        ],
    }


__all__ = [
    "is_damonlynch_rapid_photo_downloader_available",
    "damonlynch_rapid_photo_downloader_memory_add",
    "damonlynch_rapid_photo_downloader_memory_search",
    "damonlynch_rapid_photo_downloader_get_info",
]

if _DAMONLYNCH_RAPID_PHOTO_DOWNLOADER_AVAILABLE:
    _logger.info("damonlynch/rapid-photo-downloader adapter configured")
else:
    _logger.debug("damonlynch/rapid-photo-downloader adapter not configured")
