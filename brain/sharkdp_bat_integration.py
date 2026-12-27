"""bat integration for OKTIMAS.

bat (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sharkdp/bat

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHARKDP_BAT_URL',)
_SHARKDP_BAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHARKDP_BAT_ENDPOINT = _val
        break
_SHARKDP_BAT_AVAILABLE = bool(_SHARKDP_BAT_ENDPOINT)
_SHARKDP_BAT_IMPORT_ERROR = None if _SHARKDP_BAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bat adapter"
)


_logger = logging.getLogger("oktimas.sharkdp_bat")


def is_sharkdp_bat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHARKDP_BAT_AVAILABLE


def sharkdp_bat_memory_add(text: str, namespace: str = "sharkdp_bat") -> str:
    """Store a note in the OKTIMAS memory layer under the bat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sharkdp_bat_memory_search(query: str, namespace: str = "sharkdp_bat", k: int = 3) -> list:
    """Search OKTIMAS memory for bat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sharkdp_bat_get_info() -> dict:
    """Return bat integration info for discovery/registry."""
    return {
        "name": "bat",
        "repo": "https://github.com/sharkdp/bat",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SHARKDP_BAT_AVAILABLE,
        "load_error": _SHARKDP_BAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sharkdp_bat_available",
            "sharkdp_bat_memory_add",
            "sharkdp_bat_memory_search",
        ],
    }


__all__ = [
    "is_sharkdp_bat_available",
    "sharkdp_bat_memory_add",
    "sharkdp_bat_memory_search",
    "sharkdp_bat_get_info",
]

if _SHARKDP_BAT_AVAILABLE:
    _logger.info("bat adapter configured")
else:
    _logger.debug("bat adapter not configured")
