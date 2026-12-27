"""data-juicer integration for OKTIMAS.

data-juicer (Apache-2.0) [59] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datajuicer/data-juicer

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATA_JUICER_URL',)
_DATA_JUICER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATA_JUICER_ENDPOINT = _val
        break
_DATA_JUICER_AVAILABLE = bool(_DATA_JUICER_ENDPOINT)
_DATA_JUICER_IMPORT_ERROR = None if _DATA_JUICER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the data-juicer adapter"
)


_logger = logging.getLogger("oktimas.data_juicer")


def is_data_juicer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATA_JUICER_AVAILABLE


def data_juicer_memory_add(text: str, namespace: str = "data_juicer") -> str:
    """Store a note in the OKTIMAS memory layer under the data-juicer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def data_juicer_memory_search(query: str, namespace: str = "data_juicer", k: int = 3) -> list:
    """Search OKTIMAS memory for data-juicer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def data_juicer_get_info() -> dict:
    """Return data-juicer integration info for discovery/registry."""
    return {
        "name": "data-juicer",
        "repo": "https://github.com/datajuicer/data-juicer",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DATA_JUICER_AVAILABLE,
        "load_error": _DATA_JUICER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_data_juicer_available",
            "data_juicer_memory_add",
            "data_juicer_memory_search",
        ],
    }


__all__ = [
    "is_data_juicer_available",
    "data_juicer_memory_add",
    "data_juicer_memory_search",
    "data_juicer_get_info",
]

if _DATA_JUICER_AVAILABLE:
    _logger.info("data-juicer adapter configured")
else:
    _logger.debug("data-juicer adapter not configured")
