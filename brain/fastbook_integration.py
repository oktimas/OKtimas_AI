"""fastbook integration for OKTIMAS.

fastbook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastai/fastbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FASTBOOK_URL',)
_FASTBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTBOOK_ENDPOINT = _val
        break
_FASTBOOK_AVAILABLE = bool(_FASTBOOK_ENDPOINT)
_FASTBOOK_IMPORT_ERROR = None if _FASTBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fastbook adapter"
)


_logger = logging.getLogger("oktimas.fastbook")


def is_fastbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTBOOK_AVAILABLE


def fastbook_memory_add(text: str, namespace: str = "fastbook") -> str:
    """Store a note in the OKTIMAS memory layer under the fastbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastbook_memory_search(query: str, namespace: str = "fastbook", k: int = 3) -> list:
    """Search OKTIMAS memory for fastbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastbook_get_info() -> dict:
    """Return fastbook integration info for discovery/registry."""
    return {
        "name": "fastbook",
        "repo": "https://github.com/fastai/fastbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTBOOK_AVAILABLE,
        "load_error": _FASTBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastbook_available",
            "fastbook_memory_add",
            "fastbook_memory_search",
        ],
    }


__all__ = [
    "is_fastbook_available",
    "fastbook_memory_add",
    "fastbook_memory_search",
    "fastbook_get_info",
]

if _FASTBOOK_AVAILABLE:
    _logger.info("fastbook adapter configured")
else:
    _logger.debug("fastbook adapter not configured")
