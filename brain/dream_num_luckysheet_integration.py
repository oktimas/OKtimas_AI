"""dream-num/Luckysheet integration for OKTIMAS.

dream-num/Luckysheet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dream-num/luckysheet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DREAM_NUM_LUCKYSHEET_URL',)
_DREAM_NUM_LUCKYSHEET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DREAM_NUM_LUCKYSHEET_ENDPOINT = _val
        break
_DREAM_NUM_LUCKYSHEET_AVAILABLE = bool(_DREAM_NUM_LUCKYSHEET_ENDPOINT)
_DREAM_NUM_LUCKYSHEET_IMPORT_ERROR = None if _DREAM_NUM_LUCKYSHEET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dream-num/Luckysheet adapter"
)


_logger = logging.getLogger("oktimas.dream_num_luckysheet")


def is_dream_num_luckysheet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DREAM_NUM_LUCKYSHEET_AVAILABLE


def dream_num_luckysheet_memory_add(text: str, namespace: str = "dream_num_luckysheet") -> str:
    """Store a note in the OKTIMAS memory layer under the dream-num/Luckysheet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dream_num_luckysheet_memory_search(query: str, namespace: str = "dream_num_luckysheet", k: int = 3) -> list:
    """Search OKTIMAS memory for dream-num/Luckysheet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dream_num_luckysheet_get_info() -> dict:
    """Return dream-num/Luckysheet integration info for discovery/registry."""
    return {
        "name": "dream-num/Luckysheet",
        "repo": "https://github.com/dream-num/luckysheet",
        "license": "unverified",
        "kind": "adapter",
        "available": _DREAM_NUM_LUCKYSHEET_AVAILABLE,
        "load_error": _DREAM_NUM_LUCKYSHEET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dream_num_luckysheet_available",
            "dream_num_luckysheet_memory_add",
            "dream_num_luckysheet_memory_search",
        ],
    }


__all__ = [
    "is_dream_num_luckysheet_available",
    "dream_num_luckysheet_memory_add",
    "dream_num_luckysheet_memory_search",
    "dream_num_luckysheet_get_info",
]

if _DREAM_NUM_LUCKYSHEET_AVAILABLE:
    _logger.info("dream-num/Luckysheet adapter configured")
else:
    _logger.debug("dream-num/Luckysheet adapter not configured")
