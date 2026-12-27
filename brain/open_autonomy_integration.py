"""Open Autonomy integration for OKTIMAS.

Open Autonomy (unverified) [225] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/valory-xyz/open-autonomy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_AUTONOMY_URL',)
_OPEN_AUTONOMY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_AUTONOMY_ENDPOINT = _val
        break
_OPEN_AUTONOMY_AVAILABLE = bool(_OPEN_AUTONOMY_ENDPOINT)
_OPEN_AUTONOMY_IMPORT_ERROR = None if _OPEN_AUTONOMY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Autonomy adapter"
)


_logger = logging.getLogger("oktimas.open_autonomy")


def is_open_autonomy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_AUTONOMY_AVAILABLE


def open_autonomy_memory_add(text: str, namespace: str = "open_autonomy") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Autonomy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_autonomy_memory_search(query: str, namespace: str = "open_autonomy", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Autonomy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_autonomy_get_info() -> dict:
    """Return Open Autonomy integration info for discovery/registry."""
    return {
        "name": "Open Autonomy",
        "repo": "https://github.com/valory-xyz/open-autonomy",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_AUTONOMY_AVAILABLE,
        "load_error": _OPEN_AUTONOMY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_autonomy_available",
            "open_autonomy_memory_add",
            "open_autonomy_memory_search",
        ],
    }


__all__ = [
    "is_open_autonomy_available",
    "open_autonomy_memory_add",
    "open_autonomy_memory_search",
    "open_autonomy_get_info",
]

if _OPEN_AUTONOMY_AVAILABLE:
    _logger.info("Open Autonomy adapter configured")
else:
    _logger.debug("Open Autonomy adapter not configured")
