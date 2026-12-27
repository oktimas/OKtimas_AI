"""bisheng integration for OKTIMAS.

bisheng (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dataelement/bisheng

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATAELEMENT_BISHENG_URL',)
_DATAELEMENT_BISHENG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATAELEMENT_BISHENG_ENDPOINT = _val
        break
_DATAELEMENT_BISHENG_AVAILABLE = bool(_DATAELEMENT_BISHENG_ENDPOINT)
_DATAELEMENT_BISHENG_IMPORT_ERROR = None if _DATAELEMENT_BISHENG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bisheng adapter"
)


_logger = logging.getLogger("oktimas.dataelement_bisheng")


def is_dataelement_bisheng_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATAELEMENT_BISHENG_AVAILABLE


def dataelement_bisheng_memory_add(text: str, namespace: str = "dataelement_bisheng") -> str:
    """Store a note in the OKTIMAS memory layer under the bisheng namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dataelement_bisheng_memory_search(query: str, namespace: str = "dataelement_bisheng", k: int = 3) -> list:
    """Search OKTIMAS memory for bisheng notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dataelement_bisheng_get_info() -> dict:
    """Return bisheng integration info for discovery/registry."""
    return {
        "name": "bisheng",
        "repo": "https://github.com/dataelement/bisheng",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DATAELEMENT_BISHENG_AVAILABLE,
        "load_error": _DATAELEMENT_BISHENG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dataelement_bisheng_available",
            "dataelement_bisheng_memory_add",
            "dataelement_bisheng_memory_search",
        ],
    }


__all__ = [
    "is_dataelement_bisheng_available",
    "dataelement_bisheng_memory_add",
    "dataelement_bisheng_memory_search",
    "dataelement_bisheng_get_info",
]

if _DATAELEMENT_BISHENG_AVAILABLE:
    _logger.info("bisheng adapter configured")
else:
    _logger.debug("bisheng adapter not configured")
