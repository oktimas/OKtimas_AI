"""bat integration for OKTIMAS.

bat (unverified) [474] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sharkdp/bat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAT_ENDPOINT = _val
        break
_BAT_AVAILABLE = bool(_BAT_ENDPOINT)
_BAT_IMPORT_ERROR = None if _BAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bat adapter"
)


_logger = logging.getLogger("oktimas.bat")


def is_bat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAT_AVAILABLE


def bat_memory_add(text: str, namespace: str = "bat") -> str:
    """Store a note in the OKTIMAS memory layer under the bat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bat_memory_search(query: str, namespace: str = "bat", k: int = 3) -> list:
    """Search OKTIMAS memory for bat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bat_get_info() -> dict:
    """Return bat integration info for discovery/registry."""
    return {
        "name": "bat",
        "repo": "https://github.com/sharkdp/bat",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAT_AVAILABLE,
        "load_error": _BAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bat_available",
            "bat_memory_add",
            "bat_memory_search",
        ],
    }


__all__ = [
    "is_bat_available",
    "bat_memory_add",
    "bat_memory_search",
    "bat_get_info",
]

if _BAT_AVAILABLE:
    _logger.info("bat adapter configured")
else:
    _logger.debug("bat adapter not configured")
