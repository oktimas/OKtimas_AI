"""Search-R1 integration for OKTIMAS.

Search-R1 (Apache-2.0) [B60] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PeterGriffinJin/Search-R1

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEARCH_R1_DIR',)
_SEARCH_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEARCH_R1_ENDPOINT = _val
        break
_SEARCH_R1_AVAILABLE = bool(_SEARCH_R1_ENDPOINT)
_SEARCH_R1_IMPORT_ERROR = None if _SEARCH_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Search-R1 adapter"
)


_logger = logging.getLogger("oktimas.search_r1")


def is_search_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEARCH_R1_AVAILABLE


def search_r1_memory_add(text: str, namespace: str = "search_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the Search-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def search_r1_memory_search(query: str, namespace: str = "search_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for Search-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def search_r1_get_info() -> dict:
    """Return Search-R1 integration info for discovery/registry."""
    return {
        "name": "Search-R1",
        "repo": "https://github.com/PeterGriffinJin/Search-R1",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SEARCH_R1_AVAILABLE,
        "load_error": _SEARCH_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_search_r1_available",
            "search_r1_memory_add",
            "search_r1_memory_search",
        ],
    }


__all__ = [
    "is_search_r1_available",
    "search_r1_memory_add",
    "search_r1_memory_search",
    "search_r1_get_info",
]

if _SEARCH_R1_AVAILABLE:
    _logger.info("Search-R1 adapter configured")
else:
    _logger.debug("Search-R1 adapter not configured")
