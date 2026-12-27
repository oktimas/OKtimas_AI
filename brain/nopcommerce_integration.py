"""nopCommerce integration for OKTIMAS.

nopCommerce (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nopsolutions/nopcommerce

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOPCOMMERCE_URL',)
_NOPCOMMERCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOPCOMMERCE_ENDPOINT = _val
        break
_NOPCOMMERCE_AVAILABLE = bool(_NOPCOMMERCE_ENDPOINT)
_NOPCOMMERCE_IMPORT_ERROR = None if _NOPCOMMERCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nopCommerce adapter"
)


_logger = logging.getLogger("oktimas.nopcommerce")


def is_nopcommerce_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOPCOMMERCE_AVAILABLE


def nopcommerce_memory_add(text: str, namespace: str = "nopcommerce") -> str:
    """Store a note in the OKTIMAS memory layer under the nopCommerce namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nopcommerce_memory_search(query: str, namespace: str = "nopcommerce", k: int = 3) -> list:
    """Search OKTIMAS memory for nopCommerce notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nopcommerce_get_info() -> dict:
    """Return nopCommerce integration info for discovery/registry."""
    return {
        "name": "nopCommerce",
        "repo": "https://github.com/nopsolutions/nopcommerce",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOPCOMMERCE_AVAILABLE,
        "load_error": _NOPCOMMERCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nopcommerce_available",
            "nopcommerce_memory_add",
            "nopcommerce_memory_search",
        ],
    }


__all__ = [
    "is_nopcommerce_available",
    "nopcommerce_memory_add",
    "nopcommerce_memory_search",
    "nopcommerce_get_info",
]

if _NOPCOMMERCE_AVAILABLE:
    _logger.info("nopCommerce adapter configured")
else:
    _logger.debug("nopCommerce adapter not configured")
