"""sec-edgar-downloader integration for OKTIMAS.

sec-edgar-downloader (MIT License) [599] — optional Python package bridge with OKTIMAS memory.
https://github.com/jadchaar/sec-edgar-downloader

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEC_EDGAR_DOWNLOADER_AVAILABLE = False
_SEC_EDGAR_DOWNLOADER_IMPORT_ERROR = None
try:
    import sec_edgar_downloader  # type: ignore
    _SEC_EDGAR_DOWNLOADER_AVAILABLE = True
    _SEC_EDGAR_DOWNLOADER_IMPORT_ERROR = None
except BaseException as exc:
    _SEC_EDGAR_DOWNLOADER_AVAILABLE = False
    _SEC_EDGAR_DOWNLOADER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sec_edgar_downloader")
_ENV_REQUIRED = ()


def is_sec_edgar_downloader_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEC_EDGAR_DOWNLOADER_AVAILABLE


def sec_edgar_downloader_memory_add(text: str, namespace: str = "sec_edgar_downloader") -> str:
    """Store a note in the OKTIMAS memory layer under the sec-edgar-downloader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sec_edgar_downloader_memory_search(query: str, namespace: str = "sec_edgar_downloader", k: int = 3) -> list:
    """Search OKTIMAS memory for sec-edgar-downloader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sec_edgar_downloader_get_info() -> dict:
    """Return sec-edgar-downloader integration info for discovery/registry."""
    info = {
        "name": "sec-edgar-downloader",
        "repo": "https://github.com/jadchaar/sec-edgar-downloader",
        "license": "MIT License",
        "package": "sec-edgar-downloader",
        "available": _SEC_EDGAR_DOWNLOADER_AVAILABLE,
        "load_error": _SEC_EDGAR_DOWNLOADER_IMPORT_ERROR,
        "capabilities": [
            "is_sec_edgar_downloader_available",
            "sec_edgar_downloader_memory_add",
            "sec_edgar_downloader_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sec_edgar_downloader_available",
    "sec_edgar_downloader_memory_add",
    "sec_edgar_downloader_memory_search",
    "sec_edgar_downloader_get_info",
]

if _SEC_EDGAR_DOWNLOADER_AVAILABLE:
    _logger.info("sec-edgar-downloader integration loaded")
else:
    _logger.debug("sec-edgar-downloader not available - no-op bridge")
