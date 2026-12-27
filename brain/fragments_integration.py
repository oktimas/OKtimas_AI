"""fragments integration for OKTIMAS.

fragments (Apache-2.0) [68] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e2b-dev/fragments

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRAGMENTS_URL',)
_FRAGMENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRAGMENTS_ENDPOINT = _val
        break
_FRAGMENTS_AVAILABLE = bool(_FRAGMENTS_ENDPOINT)
_FRAGMENTS_IMPORT_ERROR = None if _FRAGMENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fragments adapter"
)


_logger = logging.getLogger("oktimas.fragments")


def is_fragments_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRAGMENTS_AVAILABLE


def fragments_memory_add(text: str, namespace: str = "fragments") -> str:
    """Store a note in the OKTIMAS memory layer under the fragments namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fragments_memory_search(query: str, namespace: str = "fragments", k: int = 3) -> list:
    """Search OKTIMAS memory for fragments notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fragments_get_info() -> dict:
    """Return fragments integration info for discovery/registry."""
    return {
        "name": "fragments",
        "repo": "https://github.com/e2b-dev/fragments",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _FRAGMENTS_AVAILABLE,
        "load_error": _FRAGMENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fragments_available",
            "fragments_memory_add",
            "fragments_memory_search",
        ],
    }


__all__ = [
    "is_fragments_available",
    "fragments_memory_add",
    "fragments_memory_search",
    "fragments_get_info",
]

if _FRAGMENTS_AVAILABLE:
    _logger.info("fragments adapter configured")
else:
    _logger.debug("fragments adapter not configured")
