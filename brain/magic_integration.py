"""magic integration for OKTIMAS.

magic (NOASSERTION) [79] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dtyq/magic

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGIC_URL',)
_MAGIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGIC_ENDPOINT = _val
        break
_MAGIC_AVAILABLE = bool(_MAGIC_ENDPOINT)
_MAGIC_IMPORT_ERROR = None if _MAGIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magic adapter"
)


_logger = logging.getLogger("oktimas.magic")


def is_magic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGIC_AVAILABLE


def magic_memory_add(text: str, namespace: str = "magic") -> str:
    """Store a note in the OKTIMAS memory layer under the magic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magic_memory_search(query: str, namespace: str = "magic", k: int = 3) -> list:
    """Search OKTIMAS memory for magic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magic_get_info() -> dict:
    """Return magic integration info for discovery/registry."""
    return {
        "name": "magic",
        "repo": "https://github.com/dtyq/magic",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _MAGIC_AVAILABLE,
        "load_error": _MAGIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magic_available",
            "magic_memory_add",
            "magic_memory_search",
        ],
    }


__all__ = [
    "is_magic_available",
    "magic_memory_add",
    "magic_memory_search",
    "magic_get_info",
]

if _MAGIC_AVAILABLE:
    _logger.info("magic adapter configured")
else:
    _logger.debug("magic adapter not configured")
