"""FrontAccountingERP/FA integration for OKTIMAS.

FrontAccountingERP/FA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FrontAccountingERP/FA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRONTACCOUNTINGERP_FA_URL',)
_FRONTACCOUNTINGERP_FA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRONTACCOUNTINGERP_FA_ENDPOINT = _val
        break
_FRONTACCOUNTINGERP_FA_AVAILABLE = bool(_FRONTACCOUNTINGERP_FA_ENDPOINT)
_FRONTACCOUNTINGERP_FA_IMPORT_ERROR = None if _FRONTACCOUNTINGERP_FA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FrontAccountingERP/FA adapter"
)


_logger = logging.getLogger("oktimas.frontaccountingerp_fa")


def is_frontaccountingerp_fa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRONTACCOUNTINGERP_FA_AVAILABLE


def frontaccountingerp_fa_memory_add(text: str, namespace: str = "frontaccountingerp_fa") -> str:
    """Store a note in the OKTIMAS memory layer under the FrontAccountingERP/FA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def frontaccountingerp_fa_memory_search(query: str, namespace: str = "frontaccountingerp_fa", k: int = 3) -> list:
    """Search OKTIMAS memory for FrontAccountingERP/FA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def frontaccountingerp_fa_get_info() -> dict:
    """Return FrontAccountingERP/FA integration info for discovery/registry."""
    return {
        "name": "FrontAccountingERP/FA",
        "repo": "https://github.com/FrontAccountingERP/FA",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRONTACCOUNTINGERP_FA_AVAILABLE,
        "load_error": _FRONTACCOUNTINGERP_FA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_frontaccountingerp_fa_available",
            "frontaccountingerp_fa_memory_add",
            "frontaccountingerp_fa_memory_search",
        ],
    }


__all__ = [
    "is_frontaccountingerp_fa_available",
    "frontaccountingerp_fa_memory_add",
    "frontaccountingerp_fa_memory_search",
    "frontaccountingerp_fa_get_info",
]

if _FRONTACCOUNTINGERP_FA_AVAILABLE:
    _logger.info("FrontAccountingERP/FA adapter configured")
else:
    _logger.debug("FrontAccountingERP/FA adapter not configured")
