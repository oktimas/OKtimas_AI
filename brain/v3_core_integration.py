"""Uniswap v3-core integration for OKTIMAS.

Uniswap v3-core (unverified) [619] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Uniswap/v3-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_V3_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _V3_CORE_ENDPOINT = _val
        break
_V3_CORE_AVAILABLE = bool(_V3_CORE_ENDPOINT)
_V3_CORE_IMPORT_ERROR = None if _V3_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Uniswap v3-core adapter"
)


_logger = logging.getLogger("oktimas.v3_core")


def is_v3_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _V3_CORE_AVAILABLE


def v3_core_memory_add(text: str, namespace: str = "v3_core") -> str:
    """Store a note in the OKTIMAS memory layer under the Uniswap v3-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def v3_core_memory_search(query: str, namespace: str = "v3_core", k: int = 3) -> list:
    """Search OKTIMAS memory for Uniswap v3-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def v3_core_get_info() -> dict:
    """Return Uniswap v3-core integration info for discovery/registry."""
    return {
        "name": "Uniswap v3-core",
        "repo": "https://github.com/Uniswap/v3-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _V3_CORE_AVAILABLE,
        "load_error": _V3_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_v3_core_available",
            "v3_core_memory_add",
            "v3_core_memory_search",
        ],
    }


__all__ = [
    "is_v3_core_available",
    "v3_core_memory_add",
    "v3_core_memory_search",
    "v3_core_get_info",
]

if _V3_CORE_AVAILABLE:
    _logger.info("Uniswap v3-core adapter configured")
else:
    _logger.debug("Uniswap v3-core adapter not configured")
