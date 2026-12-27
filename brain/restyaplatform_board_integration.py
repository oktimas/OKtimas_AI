"""RestyaPlatform/board integration for OKTIMAS.

RestyaPlatform/board (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RestyaPlatform/board

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RESTYAPLATFORM_BOARD_URL',)
_RESTYAPLATFORM_BOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESTYAPLATFORM_BOARD_ENDPOINT = _val
        break
_RESTYAPLATFORM_BOARD_AVAILABLE = bool(_RESTYAPLATFORM_BOARD_ENDPOINT)
_RESTYAPLATFORM_BOARD_IMPORT_ERROR = None if _RESTYAPLATFORM_BOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RestyaPlatform/board adapter"
)


_logger = logging.getLogger("oktimas.restyaplatform_board")


def is_restyaplatform_board_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESTYAPLATFORM_BOARD_AVAILABLE


def restyaplatform_board_memory_add(text: str, namespace: str = "restyaplatform_board") -> str:
    """Store a note in the OKTIMAS memory layer under the RestyaPlatform/board namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def restyaplatform_board_memory_search(query: str, namespace: str = "restyaplatform_board", k: int = 3) -> list:
    """Search OKTIMAS memory for RestyaPlatform/board notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def restyaplatform_board_get_info() -> dict:
    """Return RestyaPlatform/board integration info for discovery/registry."""
    return {
        "name": "RestyaPlatform/board",
        "repo": "https://github.com/RestyaPlatform/board",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESTYAPLATFORM_BOARD_AVAILABLE,
        "load_error": _RESTYAPLATFORM_BOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_restyaplatform_board_available",
            "restyaplatform_board_memory_add",
            "restyaplatform_board_memory_search",
        ],
    }


__all__ = [
    "is_restyaplatform_board_available",
    "restyaplatform_board_memory_add",
    "restyaplatform_board_memory_search",
    "restyaplatform_board_get_info",
]

if _RESTYAPLATFORM_BOARD_AVAILABLE:
    _logger.info("RestyaPlatform/board adapter configured")
else:
    _logger.debug("RestyaPlatform/board adapter not configured")
