"""merlin integration for OKTIMAS.

merlin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Ne0nd0g/merlin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MERLIN_URL',)
_MERLIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MERLIN_ENDPOINT = _val
        break
_MERLIN_AVAILABLE = bool(_MERLIN_ENDPOINT)
_MERLIN_IMPORT_ERROR = None if _MERLIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the merlin adapter"
)


_logger = logging.getLogger("oktimas.merlin")


def is_merlin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MERLIN_AVAILABLE


def merlin_memory_add(text: str, namespace: str = "merlin") -> str:
    """Store a note in the OKTIMAS memory layer under the merlin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def merlin_memory_search(query: str, namespace: str = "merlin", k: int = 3) -> list:
    """Search OKTIMAS memory for merlin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def merlin_get_info() -> dict:
    """Return merlin integration info for discovery/registry."""
    return {
        "name": "merlin",
        "repo": "https://github.com/Ne0nd0g/merlin",
        "license": "unverified",
        "kind": "adapter",
        "available": _MERLIN_AVAILABLE,
        "load_error": _MERLIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_merlin_available",
            "merlin_memory_add",
            "merlin_memory_search",
        ],
    }


__all__ = [
    "is_merlin_available",
    "merlin_memory_add",
    "merlin_memory_search",
    "merlin_get_info",
]

if _MERLIN_AVAILABLE:
    _logger.info("merlin adapter configured")
else:
    _logger.debug("merlin adapter not configured")
