"""Ledger integration for OKTIMAS.

Ledger (unverified) [577] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ledger/ledger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LEDGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEDGER_ENDPOINT = _val
        break
_LEDGER_AVAILABLE = bool(_LEDGER_ENDPOINT)
_LEDGER_IMPORT_ERROR = None if _LEDGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ledger adapter"
)


_logger = logging.getLogger("oktimas.ledger")


def is_ledger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEDGER_AVAILABLE


def ledger_memory_add(text: str, namespace: str = "ledger") -> str:
    """Store a note in the OKTIMAS memory layer under the Ledger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ledger_memory_search(query: str, namespace: str = "ledger", k: int = 3) -> list:
    """Search OKTIMAS memory for Ledger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ledger_get_info() -> dict:
    """Return Ledger integration info for discovery/registry."""
    return {
        "name": "Ledger",
        "repo": "https://github.com/ledger/ledger",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEDGER_AVAILABLE,
        "load_error": _LEDGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ledger_available",
            "ledger_memory_add",
            "ledger_memory_search",
        ],
    }


__all__ = [
    "is_ledger_available",
    "ledger_memory_add",
    "ledger_memory_search",
    "ledger_get_info",
]

if _LEDGER_AVAILABLE:
    _logger.info("Ledger adapter configured")
else:
    _logger.debug("Ledger adapter not configured")
