"""hive integration for OKTIMAS.

hive (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aden-hive/hive

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADEN_HIVE_HIVE_URL',)
_ADEN_HIVE_HIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADEN_HIVE_HIVE_ENDPOINT = _val
        break
_ADEN_HIVE_HIVE_AVAILABLE = bool(_ADEN_HIVE_HIVE_ENDPOINT)
_ADEN_HIVE_HIVE_IMPORT_ERROR = None if _ADEN_HIVE_HIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hive adapter"
)


_logger = logging.getLogger("oktimas.aden_hive_hive")


def is_aden_hive_hive_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADEN_HIVE_HIVE_AVAILABLE


def aden_hive_hive_memory_add(text: str, namespace: str = "aden_hive_hive") -> str:
    """Store a note in the OKTIMAS memory layer under the hive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aden_hive_hive_memory_search(query: str, namespace: str = "aden_hive_hive", k: int = 3) -> list:
    """Search OKTIMAS memory for hive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aden_hive_hive_get_info() -> dict:
    """Return hive integration info for discovery/registry."""
    return {
        "name": "hive",
        "repo": "https://github.com/aden-hive/hive",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ADEN_HIVE_HIVE_AVAILABLE,
        "load_error": _ADEN_HIVE_HIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aden_hive_hive_available",
            "aden_hive_hive_memory_add",
            "aden_hive_hive_memory_search",
        ],
    }


__all__ = [
    "is_aden_hive_hive_available",
    "aden_hive_hive_memory_add",
    "aden_hive_hive_memory_search",
    "aden_hive_hive_get_info",
]

if _ADEN_HIVE_HIVE_AVAILABLE:
    _logger.info("hive adapter configured")
else:
    _logger.debug("hive adapter not configured")
