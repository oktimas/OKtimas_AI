"""Douyin_TikTok_Download_API integration for OKTIMAS.

Douyin_TikTok_Download_API (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Evil0ctal/Douyin_TikTok_Download_API

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOUYIN_TIKTOK_DOWNLOAD_API_URL',)
_DOUYIN_TIKTOK_DOWNLOAD_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOUYIN_TIKTOK_DOWNLOAD_API_ENDPOINT = _val
        break
_DOUYIN_TIKTOK_DOWNLOAD_API_AVAILABLE = bool(_DOUYIN_TIKTOK_DOWNLOAD_API_ENDPOINT)
_DOUYIN_TIKTOK_DOWNLOAD_API_IMPORT_ERROR = None if _DOUYIN_TIKTOK_DOWNLOAD_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Douyin_TikTok_Download_API adapter"
)


_logger = logging.getLogger("oktimas.douyin_tiktok_download_api")


def is_douyin_tiktok_download_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOUYIN_TIKTOK_DOWNLOAD_API_AVAILABLE


def douyin_tiktok_download_api_memory_add(text: str, namespace: str = "douyin_tiktok_download_api") -> str:
    """Store a note in the OKTIMAS memory layer under the Douyin_TikTok_Download_API namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def douyin_tiktok_download_api_memory_search(query: str, namespace: str = "douyin_tiktok_download_api", k: int = 3) -> list:
    """Search OKTIMAS memory for Douyin_TikTok_Download_API notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def douyin_tiktok_download_api_get_info() -> dict:
    """Return Douyin_TikTok_Download_API integration info for discovery/registry."""
    return {
        "name": "Douyin_TikTok_Download_API",
        "repo": "https://github.com/Evil0ctal/Douyin_TikTok_Download_API",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOUYIN_TIKTOK_DOWNLOAD_API_AVAILABLE,
        "load_error": _DOUYIN_TIKTOK_DOWNLOAD_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_douyin_tiktok_download_api_available",
            "douyin_tiktok_download_api_memory_add",
            "douyin_tiktok_download_api_memory_search",
        ],
    }


__all__ = [
    "is_douyin_tiktok_download_api_available",
    "douyin_tiktok_download_api_memory_add",
    "douyin_tiktok_download_api_memory_search",
    "douyin_tiktok_download_api_get_info",
]

if _DOUYIN_TIKTOK_DOWNLOAD_API_AVAILABLE:
    _logger.info("Douyin_TikTok_Download_API adapter configured")
else:
    _logger.debug("Douyin_TikTok_Download_API adapter not configured")
