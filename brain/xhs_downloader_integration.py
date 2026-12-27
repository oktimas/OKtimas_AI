"""XHS-Downloader integration for OKTIMAS.

XHS-Downloader (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JoeanAmier/XHS-Downloader

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XHS_DOWNLOADER_URL',)
_XHS_DOWNLOADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XHS_DOWNLOADER_ENDPOINT = _val
        break
_XHS_DOWNLOADER_AVAILABLE = bool(_XHS_DOWNLOADER_ENDPOINT)
_XHS_DOWNLOADER_IMPORT_ERROR = None if _XHS_DOWNLOADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the XHS-Downloader adapter"
)


_logger = logging.getLogger("oktimas.xhs_downloader")


def is_xhs_downloader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XHS_DOWNLOADER_AVAILABLE


def xhs_downloader_memory_add(text: str, namespace: str = "xhs_downloader") -> str:
    """Store a note in the OKTIMAS memory layer under the XHS-Downloader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xhs_downloader_memory_search(query: str, namespace: str = "xhs_downloader", k: int = 3) -> list:
    """Search OKTIMAS memory for XHS-Downloader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xhs_downloader_get_info() -> dict:
    """Return XHS-Downloader integration info for discovery/registry."""
    return {
        "name": "XHS-Downloader",
        "repo": "https://github.com/JoeanAmier/XHS-Downloader",
        "license": "unverified",
        "kind": "adapter",
        "available": _XHS_DOWNLOADER_AVAILABLE,
        "load_error": _XHS_DOWNLOADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xhs_downloader_available",
            "xhs_downloader_memory_add",
            "xhs_downloader_memory_search",
        ],
    }


__all__ = [
    "is_xhs_downloader_available",
    "xhs_downloader_memory_add",
    "xhs_downloader_memory_search",
    "xhs_downloader_get_info",
]

if _XHS_DOWNLOADER_AVAILABLE:
    _logger.info("XHS-Downloader adapter configured")
else:
    _logger.debug("XHS-Downloader adapter not configured")
