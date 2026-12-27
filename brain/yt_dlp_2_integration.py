"""yt-dlp/yt-dlp integration for OKTIMAS.

yt-dlp/yt-dlp (unverified) [1083] — optional Python package bridge with OKTIMAS memory.
https://github.com/yt-dlp/yt-dlp

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_YT_DLP_2_AVAILABLE = False
_YT_DLP_2_IMPORT_ERROR = None
try:
    import yt_dlp  # type: ignore
    _YT_DLP_2_AVAILABLE = True
    _YT_DLP_2_IMPORT_ERROR = None
except BaseException as exc:
    _YT_DLP_2_AVAILABLE = False
    _YT_DLP_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.yt_dlp_2")
_ENV_REQUIRED = ()


def is_yt_dlp_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _YT_DLP_2_AVAILABLE


def yt_dlp_2_memory_add(text: str, namespace: str = "yt_dlp_2") -> str:
    """Store a note in the OKTIMAS memory layer under the yt-dlp/yt-dlp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yt_dlp_2_memory_search(query: str, namespace: str = "yt_dlp_2", k: int = 3) -> list:
    """Search OKTIMAS memory for yt-dlp/yt-dlp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yt_dlp_2_get_info() -> dict:
    """Return yt-dlp/yt-dlp integration info for discovery/registry."""
    info = {
        "name": "yt-dlp/yt-dlp",
        "repo": "https://github.com/yt-dlp/yt-dlp",
        "license": "unverified",
        "package": "yt-dlp",
        "available": _YT_DLP_2_AVAILABLE,
        "load_error": _YT_DLP_2_IMPORT_ERROR,
        "capabilities": [
            "is_yt_dlp_2_available",
            "yt_dlp_2_memory_add",
            "yt_dlp_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_yt_dlp_2_available",
    "yt_dlp_2_memory_add",
    "yt_dlp_2_memory_search",
    "yt_dlp_2_get_info",
]

if _YT_DLP_2_AVAILABLE:
    _logger.info("yt-dlp/yt-dlp integration loaded")
else:
    _logger.debug("yt-dlp/yt-dlp not available - no-op bridge")
