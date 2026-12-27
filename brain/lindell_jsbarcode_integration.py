"""lindell/JsBarcode integration for OKTIMAS.

lindell/JsBarcode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lindell/JsBarcode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINDELL_JSBARCODE_URL',)
_LINDELL_JSBARCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINDELL_JSBARCODE_ENDPOINT = _val
        break
_LINDELL_JSBARCODE_AVAILABLE = bool(_LINDELL_JSBARCODE_ENDPOINT)
_LINDELL_JSBARCODE_IMPORT_ERROR = None if _LINDELL_JSBARCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lindell/JsBarcode adapter"
)


_logger = logging.getLogger("oktimas.lindell_jsbarcode")


def is_lindell_jsbarcode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINDELL_JSBARCODE_AVAILABLE


def lindell_jsbarcode_memory_add(text: str, namespace: str = "lindell_jsbarcode") -> str:
    """Store a note in the OKTIMAS memory layer under the lindell/JsBarcode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lindell_jsbarcode_memory_search(query: str, namespace: str = "lindell_jsbarcode", k: int = 3) -> list:
    """Search OKTIMAS memory for lindell/JsBarcode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lindell_jsbarcode_get_info() -> dict:
    """Return lindell/JsBarcode integration info for discovery/registry."""
    return {
        "name": "lindell/JsBarcode",
        "repo": "https://github.com/lindell/JsBarcode",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINDELL_JSBARCODE_AVAILABLE,
        "load_error": _LINDELL_JSBARCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lindell_jsbarcode_available",
            "lindell_jsbarcode_memory_add",
            "lindell_jsbarcode_memory_search",
        ],
    }


__all__ = [
    "is_lindell_jsbarcode_available",
    "lindell_jsbarcode_memory_add",
    "lindell_jsbarcode_memory_search",
    "lindell_jsbarcode_get_info",
]

if _LINDELL_JSBARCODE_AVAILABLE:
    _logger.info("lindell/JsBarcode adapter configured")
else:
    _logger.debug("lindell/JsBarcode adapter not configured")
