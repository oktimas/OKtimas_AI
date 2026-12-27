"""magic integration for OKTIMAS.

magic (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dtyq/magic

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DTYQ_MAGIC_URL',)
_DTYQ_MAGIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DTYQ_MAGIC_ENDPOINT = _val
        break
_DTYQ_MAGIC_AVAILABLE = bool(_DTYQ_MAGIC_ENDPOINT)
_DTYQ_MAGIC_IMPORT_ERROR = None if _DTYQ_MAGIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magic adapter"
)


_logger = logging.getLogger("oktimas.dtyq_magic")


def is_dtyq_magic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DTYQ_MAGIC_AVAILABLE


def dtyq_magic_memory_add(text: str, namespace: str = "dtyq_magic") -> str:
    """Store a note in the OKTIMAS memory layer under the magic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dtyq_magic_memory_search(query: str, namespace: str = "dtyq_magic", k: int = 3) -> list:
    """Search OKTIMAS memory for magic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dtyq_magic_get_info() -> dict:
    """Return magic integration info for discovery/registry."""
    return {
        "name": "magic",
        "repo": "https://github.com/dtyq/magic",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _DTYQ_MAGIC_AVAILABLE,
        "load_error": _DTYQ_MAGIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dtyq_magic_available",
            "dtyq_magic_memory_add",
            "dtyq_magic_memory_search",
        ],
    }


__all__ = [
    "is_dtyq_magic_available",
    "dtyq_magic_memory_add",
    "dtyq_magic_memory_search",
    "dtyq_magic_get_info",
]

if _DTYQ_MAGIC_AVAILABLE:
    _logger.info("magic adapter configured")
else:
    _logger.debug("magic adapter not configured")
