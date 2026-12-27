"""ruilisi/fortune-sheet integration for OKTIMAS.

ruilisi/fortune-sheet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ruilisi/fortune-sheet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUILISI_FORTUNE_SHEET_URL',)
_RUILISI_FORTUNE_SHEET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUILISI_FORTUNE_SHEET_ENDPOINT = _val
        break
_RUILISI_FORTUNE_SHEET_AVAILABLE = bool(_RUILISI_FORTUNE_SHEET_ENDPOINT)
_RUILISI_FORTUNE_SHEET_IMPORT_ERROR = None if _RUILISI_FORTUNE_SHEET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ruilisi/fortune-sheet adapter"
)


_logger = logging.getLogger("oktimas.ruilisi_fortune_sheet")


def is_ruilisi_fortune_sheet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUILISI_FORTUNE_SHEET_AVAILABLE


def ruilisi_fortune_sheet_memory_add(text: str, namespace: str = "ruilisi_fortune_sheet") -> str:
    """Store a note in the OKTIMAS memory layer under the ruilisi/fortune-sheet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruilisi_fortune_sheet_memory_search(query: str, namespace: str = "ruilisi_fortune_sheet", k: int = 3) -> list:
    """Search OKTIMAS memory for ruilisi/fortune-sheet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruilisi_fortune_sheet_get_info() -> dict:
    """Return ruilisi/fortune-sheet integration info for discovery/registry."""
    return {
        "name": "ruilisi/fortune-sheet",
        "repo": "https://github.com/ruilisi/fortune-sheet",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUILISI_FORTUNE_SHEET_AVAILABLE,
        "load_error": _RUILISI_FORTUNE_SHEET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruilisi_fortune_sheet_available",
            "ruilisi_fortune_sheet_memory_add",
            "ruilisi_fortune_sheet_memory_search",
        ],
    }


__all__ = [
    "is_ruilisi_fortune_sheet_available",
    "ruilisi_fortune_sheet_memory_add",
    "ruilisi_fortune_sheet_memory_search",
    "ruilisi_fortune_sheet_get_info",
]

if _RUILISI_FORTUNE_SHEET_AVAILABLE:
    _logger.info("ruilisi/fortune-sheet adapter configured")
else:
    _logger.debug("ruilisi/fortune-sheet adapter not configured")
