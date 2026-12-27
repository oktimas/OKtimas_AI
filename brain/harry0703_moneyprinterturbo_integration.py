"""MoneyPrinterTurbo integration for OKTIMAS.

MoneyPrinterTurbo (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/harry0703/moneyprinterturbo

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARRY0703_MONEYPRINTERTURBO_URL',)
_HARRY0703_MONEYPRINTERTURBO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARRY0703_MONEYPRINTERTURBO_ENDPOINT = _val
        break
_HARRY0703_MONEYPRINTERTURBO_AVAILABLE = bool(_HARRY0703_MONEYPRINTERTURBO_ENDPOINT)
_HARRY0703_MONEYPRINTERTURBO_IMPORT_ERROR = None if _HARRY0703_MONEYPRINTERTURBO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MoneyPrinterTurbo adapter"
)


_logger = logging.getLogger("oktimas.harry0703_moneyprinterturbo")


def is_harry0703_moneyprinterturbo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARRY0703_MONEYPRINTERTURBO_AVAILABLE


def harry0703_moneyprinterturbo_memory_add(text: str, namespace: str = "harry0703_moneyprinterturbo") -> str:
    """Store a note in the OKTIMAS memory layer under the MoneyPrinterTurbo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harry0703_moneyprinterturbo_memory_search(query: str, namespace: str = "harry0703_moneyprinterturbo", k: int = 3) -> list:
    """Search OKTIMAS memory for MoneyPrinterTurbo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harry0703_moneyprinterturbo_get_info() -> dict:
    """Return MoneyPrinterTurbo integration info for discovery/registry."""
    return {
        "name": "MoneyPrinterTurbo",
        "repo": "https://github.com/harry0703/moneyprinterturbo",
        "license": "MIT",
        "kind": "adapter",
        "available": _HARRY0703_MONEYPRINTERTURBO_AVAILABLE,
        "load_error": _HARRY0703_MONEYPRINTERTURBO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harry0703_moneyprinterturbo_available",
            "harry0703_moneyprinterturbo_memory_add",
            "harry0703_moneyprinterturbo_memory_search",
        ],
    }


__all__ = [
    "is_harry0703_moneyprinterturbo_available",
    "harry0703_moneyprinterturbo_memory_add",
    "harry0703_moneyprinterturbo_memory_search",
    "harry0703_moneyprinterturbo_get_info",
]

if _HARRY0703_MONEYPRINTERTURBO_AVAILABLE:
    _logger.info("MoneyPrinterTurbo adapter configured")
else:
    _logger.debug("MoneyPrinterTurbo adapter not configured")
