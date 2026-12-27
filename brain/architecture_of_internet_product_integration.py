"""architecture.of.internet-product integration for OKTIMAS.

architecture.of.internet-product (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/davideuler/architecture.of.internet-product

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCHITECTURE_OF_INTERNET_PRODUCT_URL',)
_ARCHITECTURE_OF_INTERNET_PRODUCT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCHITECTURE_OF_INTERNET_PRODUCT_ENDPOINT = _val
        break
_ARCHITECTURE_OF_INTERNET_PRODUCT_AVAILABLE = bool(_ARCHITECTURE_OF_INTERNET_PRODUCT_ENDPOINT)
_ARCHITECTURE_OF_INTERNET_PRODUCT_IMPORT_ERROR = None if _ARCHITECTURE_OF_INTERNET_PRODUCT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the architecture.of.internet-product adapter"
)


_logger = logging.getLogger("oktimas.architecture_of_internet_product")


def is_architecture_of_internet_product_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCHITECTURE_OF_INTERNET_PRODUCT_AVAILABLE


def architecture_of_internet_product_memory_add(text: str, namespace: str = "architecture_of_internet_product") -> str:
    """Store a note in the OKTIMAS memory layer under the architecture.of.internet-product namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def architecture_of_internet_product_memory_search(query: str, namespace: str = "architecture_of_internet_product", k: int = 3) -> list:
    """Search OKTIMAS memory for architecture.of.internet-product notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def architecture_of_internet_product_get_info() -> dict:
    """Return architecture.of.internet-product integration info for discovery/registry."""
    return {
        "name": "architecture.of.internet-product",
        "repo": "https://github.com/davideuler/architecture.of.internet-product",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARCHITECTURE_OF_INTERNET_PRODUCT_AVAILABLE,
        "load_error": _ARCHITECTURE_OF_INTERNET_PRODUCT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_architecture_of_internet_product_available",
            "architecture_of_internet_product_memory_add",
            "architecture_of_internet_product_memory_search",
        ],
    }


__all__ = [
    "is_architecture_of_internet_product_available",
    "architecture_of_internet_product_memory_add",
    "architecture_of_internet_product_memory_search",
    "architecture_of_internet_product_get_info",
]

if _ARCHITECTURE_OF_INTERNET_PRODUCT_AVAILABLE:
    _logger.info("architecture.of.internet-product adapter configured")
else:
    _logger.debug("architecture.of.internet-product adapter not configured")
