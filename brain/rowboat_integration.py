"""rowboat integration for OKTIMAS.

rowboat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rowboatlabs/rowboat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROWBOAT_URL',)
_ROWBOAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROWBOAT_ENDPOINT = _val
        break
_ROWBOAT_AVAILABLE = bool(_ROWBOAT_ENDPOINT)
_ROWBOAT_IMPORT_ERROR = None if _ROWBOAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rowboat adapter"
)


_logger = logging.getLogger("oktimas.rowboat")


def is_rowboat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROWBOAT_AVAILABLE


def rowboat_memory_add(text: str, namespace: str = "rowboat") -> str:
    """Store a note in the OKTIMAS memory layer under the rowboat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rowboat_memory_search(query: str, namespace: str = "rowboat", k: int = 3) -> list:
    """Search OKTIMAS memory for rowboat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rowboat_get_info() -> dict:
    """Return rowboat integration info for discovery/registry."""
    return {
        "name": "rowboat",
        "repo": "https://github.com/rowboatlabs/rowboat",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROWBOAT_AVAILABLE,
        "load_error": _ROWBOAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rowboat_available",
            "rowboat_memory_add",
            "rowboat_memory_search",
        ],
    }


__all__ = [
    "is_rowboat_available",
    "rowboat_memory_add",
    "rowboat_memory_search",
    "rowboat_get_info",
]

if _ROWBOAT_AVAILABLE:
    _logger.info("rowboat adapter configured")
else:
    _logger.debug("rowboat adapter not configured")
