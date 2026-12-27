"""coinbase/coinbase-commerce-python integration for OKTIMAS.

coinbase/coinbase-commerce-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coinbase/coinbase-commerce-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COINBASE_COINBASE_COMMERCE_PYTHON_URL',)
_COINBASE_COINBASE_COMMERCE_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COINBASE_COINBASE_COMMERCE_PYTHON_ENDPOINT = _val
        break
_COINBASE_COINBASE_COMMERCE_PYTHON_AVAILABLE = bool(_COINBASE_COINBASE_COMMERCE_PYTHON_ENDPOINT)
_COINBASE_COINBASE_COMMERCE_PYTHON_IMPORT_ERROR = None if _COINBASE_COINBASE_COMMERCE_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the coinbase/coinbase-commerce-python adapter"
)


_logger = logging.getLogger("oktimas.coinbase_coinbase_commerce_python")


def is_coinbase_coinbase_commerce_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COINBASE_COINBASE_COMMERCE_PYTHON_AVAILABLE


def coinbase_coinbase_commerce_python_memory_add(text: str, namespace: str = "coinbase_coinbase_commerce_python") -> str:
    """Store a note in the OKTIMAS memory layer under the coinbase/coinbase-commerce-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coinbase_coinbase_commerce_python_memory_search(query: str, namespace: str = "coinbase_coinbase_commerce_python", k: int = 3) -> list:
    """Search OKTIMAS memory for coinbase/coinbase-commerce-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coinbase_coinbase_commerce_python_get_info() -> dict:
    """Return coinbase/coinbase-commerce-python integration info for discovery/registry."""
    return {
        "name": "coinbase/coinbase-commerce-python",
        "repo": "https://github.com/coinbase/coinbase-commerce-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _COINBASE_COINBASE_COMMERCE_PYTHON_AVAILABLE,
        "load_error": _COINBASE_COINBASE_COMMERCE_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coinbase_coinbase_commerce_python_available",
            "coinbase_coinbase_commerce_python_memory_add",
            "coinbase_coinbase_commerce_python_memory_search",
        ],
    }


__all__ = [
    "is_coinbase_coinbase_commerce_python_available",
    "coinbase_coinbase_commerce_python_memory_add",
    "coinbase_coinbase_commerce_python_memory_search",
    "coinbase_coinbase_commerce_python_get_info",
]

if _COINBASE_COINBASE_COMMERCE_PYTHON_AVAILABLE:
    _logger.info("coinbase/coinbase-commerce-python adapter configured")
else:
    _logger.debug("coinbase/coinbase-commerce-python adapter not configured")
