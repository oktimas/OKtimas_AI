"""hive integration for OKTIMAS.

hive (Apache-2.0) [5] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aden-hive/hive

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIVE_I_URL',)
_HIVE_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIVE_I_ENDPOINT = _val
        break
_HIVE_I_AVAILABLE = bool(_HIVE_I_ENDPOINT)
_HIVE_I_IMPORT_ERROR = None if _HIVE_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hive adapter"
)


_logger = logging.getLogger("oktimas.hive_i")


def is_hive_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIVE_I_AVAILABLE


def hive_i_memory_add(text: str, namespace: str = "hive_i") -> str:
    """Store a note in the OKTIMAS memory layer under the hive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hive_i_memory_search(query: str, namespace: str = "hive_i", k: int = 3) -> list:
    """Search OKTIMAS memory for hive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hive_i_get_info() -> dict:
    """Return hive integration info for discovery/registry."""
    return {
        "name": "hive",
        "repo": "https://github.com/aden-hive/hive",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HIVE_I_AVAILABLE,
        "load_error": _HIVE_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hive_i_available",
            "hive_i_memory_add",
            "hive_i_memory_search",
        ],
    }


__all__ = [
    "is_hive_i_available",
    "hive_i_memory_add",
    "hive_i_memory_search",
    "hive_i_get_info",
]

if _HIVE_I_AVAILABLE:
    _logger.info("hive adapter configured")
else:
    _logger.debug("hive adapter not configured")
