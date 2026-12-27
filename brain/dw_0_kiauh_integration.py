"""dw-0/kiauh integration for OKTIMAS.

dw-0/kiauh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dw-0/kiauh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DW_0_KIAUH_URL',)
_DW_0_KIAUH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DW_0_KIAUH_ENDPOINT = _val
        break
_DW_0_KIAUH_AVAILABLE = bool(_DW_0_KIAUH_ENDPOINT)
_DW_0_KIAUH_IMPORT_ERROR = None if _DW_0_KIAUH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dw-0/kiauh adapter"
)


_logger = logging.getLogger("oktimas.dw_0_kiauh")


def is_dw_0_kiauh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DW_0_KIAUH_AVAILABLE


def dw_0_kiauh_memory_add(text: str, namespace: str = "dw_0_kiauh") -> str:
    """Store a note in the OKTIMAS memory layer under the dw-0/kiauh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dw_0_kiauh_memory_search(query: str, namespace: str = "dw_0_kiauh", k: int = 3) -> list:
    """Search OKTIMAS memory for dw-0/kiauh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dw_0_kiauh_get_info() -> dict:
    """Return dw-0/kiauh integration info for discovery/registry."""
    return {
        "name": "dw-0/kiauh",
        "repo": "https://github.com/dw-0/kiauh",
        "license": "unverified",
        "kind": "adapter",
        "available": _DW_0_KIAUH_AVAILABLE,
        "load_error": _DW_0_KIAUH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dw_0_kiauh_available",
            "dw_0_kiauh_memory_add",
            "dw_0_kiauh_memory_search",
        ],
    }


__all__ = [
    "is_dw_0_kiauh_available",
    "dw_0_kiauh_memory_add",
    "dw_0_kiauh_memory_search",
    "dw_0_kiauh_get_info",
]

if _DW_0_KIAUH_AVAILABLE:
    _logger.info("dw-0/kiauh adapter configured")
else:
    _logger.debug("dw-0/kiauh adapter not configured")
