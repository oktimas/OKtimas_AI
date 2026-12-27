"""img2table integration for OKTIMAS.

img2table (unverified) [659] — optional Python package bridge with OKTIMAS memory.
https://github.com/xavctn/img2table

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_IMG2TABLE_AVAILABLE = False
_IMG2TABLE_IMPORT_ERROR = None
try:
    import img2table  # type: ignore
    _IMG2TABLE_AVAILABLE = True
    _IMG2TABLE_IMPORT_ERROR = None
except BaseException as exc:
    _IMG2TABLE_AVAILABLE = False
    _IMG2TABLE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.img2table")
_ENV_REQUIRED = ()


def is_img2table_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _IMG2TABLE_AVAILABLE


def img2table_memory_add(text: str, namespace: str = "img2table") -> str:
    """Store a note in the OKTIMAS memory layer under the img2table namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def img2table_memory_search(query: str, namespace: str = "img2table", k: int = 3) -> list:
    """Search OKTIMAS memory for img2table notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def img2table_get_info() -> dict:
    """Return img2table integration info for discovery/registry."""
    info = {
        "name": "img2table",
        "repo": "https://github.com/xavctn/img2table",
        "license": "unverified",
        "package": "img2table",
        "available": _IMG2TABLE_AVAILABLE,
        "load_error": _IMG2TABLE_IMPORT_ERROR,
        "capabilities": [
            "is_img2table_available",
            "img2table_memory_add",
            "img2table_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_img2table_available",
    "img2table_memory_add",
    "img2table_memory_search",
    "img2table_get_info",
]

if _IMG2TABLE_AVAILABLE:
    _logger.info("img2table integration loaded")
else:
    _logger.debug("img2table not available - no-op bridge")
