"""ledgersmb/LedgerSMB integration for OKTIMAS.

ledgersmb/LedgerSMB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ledgersmb/LedgerSMB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEDGERSMB_LEDGERSMB_URL',)
_LEDGERSMB_LEDGERSMB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEDGERSMB_LEDGERSMB_ENDPOINT = _val
        break
_LEDGERSMB_LEDGERSMB_AVAILABLE = bool(_LEDGERSMB_LEDGERSMB_ENDPOINT)
_LEDGERSMB_LEDGERSMB_IMPORT_ERROR = None if _LEDGERSMB_LEDGERSMB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ledgersmb/LedgerSMB adapter"
)


_logger = logging.getLogger("oktimas.ledgersmb_ledgersmb")


def is_ledgersmb_ledgersmb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEDGERSMB_LEDGERSMB_AVAILABLE


def ledgersmb_ledgersmb_memory_add(text: str, namespace: str = "ledgersmb_ledgersmb") -> str:
    """Store a note in the OKTIMAS memory layer under the ledgersmb/LedgerSMB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ledgersmb_ledgersmb_memory_search(query: str, namespace: str = "ledgersmb_ledgersmb", k: int = 3) -> list:
    """Search OKTIMAS memory for ledgersmb/LedgerSMB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ledgersmb_ledgersmb_get_info() -> dict:
    """Return ledgersmb/LedgerSMB integration info for discovery/registry."""
    return {
        "name": "ledgersmb/LedgerSMB",
        "repo": "https://github.com/ledgersmb/LedgerSMB",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEDGERSMB_LEDGERSMB_AVAILABLE,
        "load_error": _LEDGERSMB_LEDGERSMB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ledgersmb_ledgersmb_available",
            "ledgersmb_ledgersmb_memory_add",
            "ledgersmb_ledgersmb_memory_search",
        ],
    }


__all__ = [
    "is_ledgersmb_ledgersmb_available",
    "ledgersmb_ledgersmb_memory_add",
    "ledgersmb_ledgersmb_memory_search",
    "ledgersmb_ledgersmb_get_info",
]

if _LEDGERSMB_LEDGERSMB_AVAILABLE:
    _logger.info("ledgersmb/LedgerSMB adapter configured")
else:
    _logger.debug("ledgersmb/LedgerSMB adapter not configured")
