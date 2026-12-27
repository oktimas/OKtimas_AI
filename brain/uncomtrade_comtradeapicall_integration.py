"""uncomtrade/comtradeapicall integration for OKTIMAS.

uncomtrade/comtradeapicall (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uncomtrade/comtradeapicall

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNCOMTRADE_COMTRADEAPICALL_URL',)
_UNCOMTRADE_COMTRADEAPICALL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNCOMTRADE_COMTRADEAPICALL_ENDPOINT = _val
        break
_UNCOMTRADE_COMTRADEAPICALL_AVAILABLE = bool(_UNCOMTRADE_COMTRADEAPICALL_ENDPOINT)
_UNCOMTRADE_COMTRADEAPICALL_IMPORT_ERROR = None if _UNCOMTRADE_COMTRADEAPICALL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the uncomtrade/comtradeapicall adapter"
)


_logger = logging.getLogger("oktimas.uncomtrade_comtradeapicall")


def is_uncomtrade_comtradeapicall_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNCOMTRADE_COMTRADEAPICALL_AVAILABLE


def uncomtrade_comtradeapicall_memory_add(text: str, namespace: str = "uncomtrade_comtradeapicall") -> str:
    """Store a note in the OKTIMAS memory layer under the uncomtrade/comtradeapicall namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uncomtrade_comtradeapicall_memory_search(query: str, namespace: str = "uncomtrade_comtradeapicall", k: int = 3) -> list:
    """Search OKTIMAS memory for uncomtrade/comtradeapicall notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uncomtrade_comtradeapicall_get_info() -> dict:
    """Return uncomtrade/comtradeapicall integration info for discovery/registry."""
    return {
        "name": "uncomtrade/comtradeapicall",
        "repo": "https://github.com/uncomtrade/comtradeapicall",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNCOMTRADE_COMTRADEAPICALL_AVAILABLE,
        "load_error": _UNCOMTRADE_COMTRADEAPICALL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uncomtrade_comtradeapicall_available",
            "uncomtrade_comtradeapicall_memory_add",
            "uncomtrade_comtradeapicall_memory_search",
        ],
    }


__all__ = [
    "is_uncomtrade_comtradeapicall_available",
    "uncomtrade_comtradeapicall_memory_add",
    "uncomtrade_comtradeapicall_memory_search",
    "uncomtrade_comtradeapicall_get_info",
]

if _UNCOMTRADE_COMTRADEAPICALL_AVAILABLE:
    _logger.info("uncomtrade/comtradeapicall adapter configured")
else:
    _logger.debug("uncomtrade/comtradeapicall adapter not configured")
