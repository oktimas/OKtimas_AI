"""swarms integration for OKTIMAS.

swarms (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kyegomez/swarms

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KYEGOMEZ_SWARMS_URL',)
_KYEGOMEZ_SWARMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KYEGOMEZ_SWARMS_ENDPOINT = _val
        break
_KYEGOMEZ_SWARMS_AVAILABLE = bool(_KYEGOMEZ_SWARMS_ENDPOINT)
_KYEGOMEZ_SWARMS_IMPORT_ERROR = None if _KYEGOMEZ_SWARMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the swarms adapter"
)


_logger = logging.getLogger("oktimas.kyegomez_swarms")


def is_kyegomez_swarms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KYEGOMEZ_SWARMS_AVAILABLE


def kyegomez_swarms_memory_add(text: str, namespace: str = "kyegomez_swarms") -> str:
    """Store a note in the OKTIMAS memory layer under the swarms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kyegomez_swarms_memory_search(query: str, namespace: str = "kyegomez_swarms", k: int = 3) -> list:
    """Search OKTIMAS memory for swarms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kyegomez_swarms_get_info() -> dict:
    """Return swarms integration info for discovery/registry."""
    return {
        "name": "swarms",
        "repo": "https://github.com/kyegomez/swarms",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KYEGOMEZ_SWARMS_AVAILABLE,
        "load_error": _KYEGOMEZ_SWARMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kyegomez_swarms_available",
            "kyegomez_swarms_memory_add",
            "kyegomez_swarms_memory_search",
        ],
    }


__all__ = [
    "is_kyegomez_swarms_available",
    "kyegomez_swarms_memory_add",
    "kyegomez_swarms_memory_search",
    "kyegomez_swarms_get_info",
]

if _KYEGOMEZ_SWARMS_AVAILABLE:
    _logger.info("swarms adapter configured")
else:
    _logger.debug("swarms adapter not configured")
