"""harry0703/MoneyPrinterTurbo integration for OKTIMAS.

harry0703/MoneyPrinterTurbo (MIT) [1634] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/harry0703/MoneyPrinterTurbo

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MONEYPRINTERTURBO_URL',)
_MONEYPRINTERTURBO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MONEYPRINTERTURBO_ENDPOINT = _val
        break
_MONEYPRINTERTURBO_AVAILABLE = bool(_MONEYPRINTERTURBO_ENDPOINT)
_MONEYPRINTERTURBO_IMPORT_ERROR = None if _MONEYPRINTERTURBO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the harry0703/MoneyPrinterTurbo adapter"
)


_logger = logging.getLogger("oktimas.moneyprinterturbo")


def is_moneyprinterturbo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MONEYPRINTERTURBO_AVAILABLE


def moneyprinterturbo_memory_add(text: str, namespace: str = "moneyprinterturbo") -> str:
    """Store a note in the OKTIMAS memory layer under the harry0703/MoneyPrinterTurbo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moneyprinterturbo_memory_search(query: str, namespace: str = "moneyprinterturbo", k: int = 3) -> list:
    """Search OKTIMAS memory for harry0703/MoneyPrinterTurbo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moneyprinterturbo_get_info() -> dict:
    """Return harry0703/MoneyPrinterTurbo integration info for discovery/registry."""
    return {
        "name": "harry0703/MoneyPrinterTurbo",
        "repo": "https://github.com/harry0703/MoneyPrinterTurbo",
        "license": "MIT",
        "kind": "adapter",
        "available": _MONEYPRINTERTURBO_AVAILABLE,
        "load_error": _MONEYPRINTERTURBO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moneyprinterturbo_available",
            "moneyprinterturbo_memory_add",
            "moneyprinterturbo_memory_search",
        ],
    }


__all__ = [
    "is_moneyprinterturbo_available",
    "moneyprinterturbo_memory_add",
    "moneyprinterturbo_memory_search",
    "moneyprinterturbo_get_info",
]

if _MONEYPRINTERTURBO_AVAILABLE:
    _logger.info("harry0703/MoneyPrinterTurbo adapter configured")
else:
    _logger.debug("harry0703/MoneyPrinterTurbo adapter not configured")
