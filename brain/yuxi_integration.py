"""Yuxi integration for OKTIMAS.

Yuxi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xerrors/yuxi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YUXI_URL',)
_YUXI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YUXI_ENDPOINT = _val
        break
_YUXI_AVAILABLE = bool(_YUXI_ENDPOINT)
_YUXI_IMPORT_ERROR = None if _YUXI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yuxi adapter"
)


_logger = logging.getLogger("oktimas.yuxi")


def is_yuxi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YUXI_AVAILABLE


def yuxi_memory_add(text: str, namespace: str = "yuxi") -> str:
    """Store a note in the OKTIMAS memory layer under the Yuxi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yuxi_memory_search(query: str, namespace: str = "yuxi", k: int = 3) -> list:
    """Search OKTIMAS memory for Yuxi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yuxi_get_info() -> dict:
    """Return Yuxi integration info for discovery/registry."""
    return {
        "name": "Yuxi",
        "repo": "https://github.com/xerrors/yuxi",
        "license": "unverified",
        "kind": "adapter",
        "available": _YUXI_AVAILABLE,
        "load_error": _YUXI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yuxi_available",
            "yuxi_memory_add",
            "yuxi_memory_search",
        ],
    }


__all__ = [
    "is_yuxi_available",
    "yuxi_memory_add",
    "yuxi_memory_search",
    "yuxi_get_info",
]

if _YUXI_AVAILABLE:
    _logger.info("Yuxi adapter configured")
else:
    _logger.debug("Yuxi adapter not configured")
