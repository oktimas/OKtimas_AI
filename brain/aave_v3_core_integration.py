"""Aave v3-core integration for OKTIMAS.

Aave v3-core (unverified) [620] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aave/aave-v3-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AAVE_V3_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AAVE_V3_CORE_ENDPOINT = _val
        break
_AAVE_V3_CORE_AVAILABLE = bool(_AAVE_V3_CORE_ENDPOINT)
_AAVE_V3_CORE_IMPORT_ERROR = None if _AAVE_V3_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Aave v3-core adapter"
)


_logger = logging.getLogger("oktimas.aave_v3_core")


def is_aave_v3_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AAVE_V3_CORE_AVAILABLE


def aave_v3_core_memory_add(text: str, namespace: str = "aave_v3_core") -> str:
    """Store a note in the OKTIMAS memory layer under the Aave v3-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aave_v3_core_memory_search(query: str, namespace: str = "aave_v3_core", k: int = 3) -> list:
    """Search OKTIMAS memory for Aave v3-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aave_v3_core_get_info() -> dict:
    """Return Aave v3-core integration info for discovery/registry."""
    return {
        "name": "Aave v3-core",
        "repo": "https://github.com/aave/aave-v3-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _AAVE_V3_CORE_AVAILABLE,
        "load_error": _AAVE_V3_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aave_v3_core_available",
            "aave_v3_core_memory_add",
            "aave_v3_core_memory_search",
        ],
    }


__all__ = [
    "is_aave_v3_core_available",
    "aave_v3_core_memory_add",
    "aave_v3_core_memory_search",
    "aave_v3_core_get_info",
]

if _AAVE_V3_CORE_AVAILABLE:
    _logger.info("Aave v3-core adapter configured")
else:
    _logger.debug("Aave v3-core adapter not configured")
