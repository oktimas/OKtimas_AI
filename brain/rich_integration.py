"""rich integration for OKTIMAS.

rich (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Textualize/rich

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RICH_URL',)
_RICH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RICH_ENDPOINT = _val
        break
_RICH_AVAILABLE = bool(_RICH_ENDPOINT)
_RICH_IMPORT_ERROR = None if _RICH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rich adapter"
)


_logger = logging.getLogger("oktimas.rich")


def is_rich_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RICH_AVAILABLE


def rich_memory_add(text: str, namespace: str = "rich") -> str:
    """Store a note in the OKTIMAS memory layer under the rich namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rich_memory_search(query: str, namespace: str = "rich", k: int = 3) -> list:
    """Search OKTIMAS memory for rich notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rich_get_info() -> dict:
    """Return rich integration info for discovery/registry."""
    return {
        "name": "rich",
        "repo": "https://github.com/Textualize/rich",
        "license": "unverified",
        "kind": "adapter",
        "available": _RICH_AVAILABLE,
        "load_error": _RICH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rich_available",
            "rich_memory_add",
            "rich_memory_search",
        ],
    }


__all__ = [
    "is_rich_available",
    "rich_memory_add",
    "rich_memory_search",
    "rich_get_info",
]

if _RICH_AVAILABLE:
    _logger.info("rich adapter configured")
else:
    _logger.debug("rich adapter not configured")
