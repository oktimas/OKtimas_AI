"""bisheng integration for OKTIMAS.

bisheng (Apache-2.0) [70] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dataelement/bisheng

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BISHENG_I_URL',)
_BISHENG_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BISHENG_I_ENDPOINT = _val
        break
_BISHENG_I_AVAILABLE = bool(_BISHENG_I_ENDPOINT)
_BISHENG_I_IMPORT_ERROR = None if _BISHENG_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bisheng adapter"
)


_logger = logging.getLogger("oktimas.bisheng_i")


def is_bisheng_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BISHENG_I_AVAILABLE


def bisheng_i_memory_add(text: str, namespace: str = "bisheng_i") -> str:
    """Store a note in the OKTIMAS memory layer under the bisheng namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bisheng_i_memory_search(query: str, namespace: str = "bisheng_i", k: int = 3) -> list:
    """Search OKTIMAS memory for bisheng notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bisheng_i_get_info() -> dict:
    """Return bisheng integration info for discovery/registry."""
    return {
        "name": "bisheng",
        "repo": "https://github.com/dataelement/bisheng",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BISHENG_I_AVAILABLE,
        "load_error": _BISHENG_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bisheng_i_available",
            "bisheng_i_memory_add",
            "bisheng_i_memory_search",
        ],
    }


__all__ = [
    "is_bisheng_i_available",
    "bisheng_i_memory_add",
    "bisheng_i_memory_search",
    "bisheng_i_get_info",
]

if _BISHENG_I_AVAILABLE:
    _logger.info("bisheng adapter configured")
else:
    _logger.debug("bisheng adapter not configured")
