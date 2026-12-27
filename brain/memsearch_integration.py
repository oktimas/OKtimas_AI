"""memsearch integration for OKTIMAS.

memsearch (MIT) [110] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zilliztech/memsearch

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEMSEARCH_URL',)
_MEMSEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEMSEARCH_ENDPOINT = _val
        break
_MEMSEARCH_AVAILABLE = bool(_MEMSEARCH_ENDPOINT)
_MEMSEARCH_IMPORT_ERROR = None if _MEMSEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the memsearch adapter"
)


_logger = logging.getLogger("oktimas.memsearch")


def is_memsearch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEMSEARCH_AVAILABLE


def memsearch_memory_add(text: str, namespace: str = "memsearch") -> str:
    """Store a note in the OKTIMAS memory layer under the memsearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def memsearch_memory_search(query: str, namespace: str = "memsearch", k: int = 3) -> list:
    """Search OKTIMAS memory for memsearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def memsearch_get_info() -> dict:
    """Return memsearch integration info for discovery/registry."""
    return {
        "name": "memsearch",
        "repo": "https://github.com/zilliztech/memsearch",
        "license": "MIT",
        "kind": "adapter",
        "available": _MEMSEARCH_AVAILABLE,
        "load_error": _MEMSEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_memsearch_available",
            "memsearch_memory_add",
            "memsearch_memory_search",
        ],
    }


__all__ = [
    "is_memsearch_available",
    "memsearch_memory_add",
    "memsearch_memory_search",
    "memsearch_get_info",
]

if _MEMSEARCH_AVAILABLE:
    _logger.info("memsearch adapter configured")
else:
    _logger.debug("memsearch adapter not configured")
