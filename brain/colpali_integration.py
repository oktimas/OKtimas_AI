"""ColPali integration for OKTIMAS.

ColPali (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/illuin-tech/colpali

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COLPALI_URL',)
_COLPALI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COLPALI_ENDPOINT = _val
        break
_COLPALI_AVAILABLE = bool(_COLPALI_ENDPOINT)
_COLPALI_IMPORT_ERROR = None if _COLPALI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ColPali adapter"
)


_logger = logging.getLogger("oktimas.colpali")


def is_colpali_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COLPALI_AVAILABLE


def colpali_memory_add(text: str, namespace: str = "colpali") -> str:
    """Store a note in the OKTIMAS memory layer under the ColPali namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def colpali_memory_search(query: str, namespace: str = "colpali", k: int = 3) -> list:
    """Search OKTIMAS memory for ColPali notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def colpali_get_info() -> dict:
    """Return ColPali integration info for discovery/registry."""
    return {
        "name": "ColPali",
        "repo": "https://github.com/illuin-tech/colpali",
        "license": "unverified",
        "kind": "adapter",
        "available": _COLPALI_AVAILABLE,
        "load_error": _COLPALI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_colpali_available",
            "colpali_memory_add",
            "colpali_memory_search",
        ],
    }


__all__ = [
    "is_colpali_available",
    "colpali_memory_add",
    "colpali_memory_search",
    "colpali_get_info",
]

if _COLPALI_AVAILABLE:
    _logger.info("ColPali adapter configured")
else:
    _logger.debug("ColPali adapter not configured")
