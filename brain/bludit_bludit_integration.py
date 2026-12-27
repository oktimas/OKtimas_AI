"""bludit/bludit integration for OKTIMAS.

bludit/bludit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bludit/bludit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLUDIT_BLUDIT_URL',)
_BLUDIT_BLUDIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLUDIT_BLUDIT_ENDPOINT = _val
        break
_BLUDIT_BLUDIT_AVAILABLE = bool(_BLUDIT_BLUDIT_ENDPOINT)
_BLUDIT_BLUDIT_IMPORT_ERROR = None if _BLUDIT_BLUDIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bludit/bludit adapter"
)


_logger = logging.getLogger("oktimas.bludit_bludit")


def is_bludit_bludit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLUDIT_BLUDIT_AVAILABLE


def bludit_bludit_memory_add(text: str, namespace: str = "bludit_bludit") -> str:
    """Store a note in the OKTIMAS memory layer under the bludit/bludit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bludit_bludit_memory_search(query: str, namespace: str = "bludit_bludit", k: int = 3) -> list:
    """Search OKTIMAS memory for bludit/bludit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bludit_bludit_get_info() -> dict:
    """Return bludit/bludit integration info for discovery/registry."""
    return {
        "name": "bludit/bludit",
        "repo": "https://github.com/bludit/bludit",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLUDIT_BLUDIT_AVAILABLE,
        "load_error": _BLUDIT_BLUDIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bludit_bludit_available",
            "bludit_bludit_memory_add",
            "bludit_bludit_memory_search",
        ],
    }


__all__ = [
    "is_bludit_bludit_available",
    "bludit_bludit_memory_add",
    "bludit_bludit_memory_search",
    "bludit_bludit_get_info",
]

if _BLUDIT_BLUDIT_AVAILABLE:
    _logger.info("bludit/bludit adapter configured")
else:
    _logger.debug("bludit/bludit adapter not configured")
