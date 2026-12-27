"""Apache Fineract integration for OKTIMAS.

Apache Fineract (unverified) [610] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/fineract

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FINERACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FINERACT_ENDPOINT = _val
        break
_FINERACT_AVAILABLE = bool(_FINERACT_ENDPOINT)
_FINERACT_IMPORT_ERROR = None if _FINERACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Fineract adapter"
)


_logger = logging.getLogger("oktimas.fineract")


def is_fineract_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FINERACT_AVAILABLE


def fineract_memory_add(text: str, namespace: str = "fineract") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Fineract namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fineract_memory_search(query: str, namespace: str = "fineract", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Fineract notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fineract_get_info() -> dict:
    """Return Apache Fineract integration info for discovery/registry."""
    return {
        "name": "Apache Fineract",
        "repo": "https://github.com/apache/fineract",
        "license": "unverified",
        "kind": "adapter",
        "available": _FINERACT_AVAILABLE,
        "load_error": _FINERACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fineract_available",
            "fineract_memory_add",
            "fineract_memory_search",
        ],
    }


__all__ = [
    "is_fineract_available",
    "fineract_memory_add",
    "fineract_memory_search",
    "fineract_get_info",
]

if _FINERACT_AVAILABLE:
    _logger.info("Apache Fineract adapter configured")
else:
    _logger.debug("Apache Fineract adapter not configured")
