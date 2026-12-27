"""zeptoclaw integration for OKTIMAS.

zeptoclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qhkm/zeptoclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEPTOCLAW_URL',)
_ZEPTOCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEPTOCLAW_ENDPOINT = _val
        break
_ZEPTOCLAW_AVAILABLE = bool(_ZEPTOCLAW_ENDPOINT)
_ZEPTOCLAW_IMPORT_ERROR = None if _ZEPTOCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zeptoclaw adapter"
)


_logger = logging.getLogger("oktimas.zeptoclaw")


def is_zeptoclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEPTOCLAW_AVAILABLE


def zeptoclaw_memory_add(text: str, namespace: str = "zeptoclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the zeptoclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zeptoclaw_memory_search(query: str, namespace: str = "zeptoclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for zeptoclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zeptoclaw_get_info() -> dict:
    """Return zeptoclaw integration info for discovery/registry."""
    return {
        "name": "zeptoclaw",
        "repo": "https://github.com/qhkm/zeptoclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEPTOCLAW_AVAILABLE,
        "load_error": _ZEPTOCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zeptoclaw_available",
            "zeptoclaw_memory_add",
            "zeptoclaw_memory_search",
        ],
    }


__all__ = [
    "is_zeptoclaw_available",
    "zeptoclaw_memory_add",
    "zeptoclaw_memory_search",
    "zeptoclaw_get_info",
]

if _ZEPTOCLAW_AVAILABLE:
    _logger.info("zeptoclaw adapter configured")
else:
    _logger.debug("zeptoclaw adapter not configured")
