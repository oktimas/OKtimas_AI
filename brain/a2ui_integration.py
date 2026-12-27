"""a2ui integration for OKTIMAS.

a2ui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/a2ui-project/a2ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('A2UI_URL',)
_A2UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _A2UI_ENDPOINT = _val
        break
_A2UI_AVAILABLE = bool(_A2UI_ENDPOINT)
_A2UI_IMPORT_ERROR = None if _A2UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the a2ui adapter"
)


_logger = logging.getLogger("oktimas.a2ui")


def is_a2ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _A2UI_AVAILABLE


def a2ui_memory_add(text: str, namespace: str = "a2ui") -> str:
    """Store a note in the OKTIMAS memory layer under the a2ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def a2ui_memory_search(query: str, namespace: str = "a2ui", k: int = 3) -> list:
    """Search OKTIMAS memory for a2ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def a2ui_get_info() -> dict:
    """Return a2ui integration info for discovery/registry."""
    return {
        "name": "a2ui",
        "repo": "https://github.com/a2ui-project/a2ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _A2UI_AVAILABLE,
        "load_error": _A2UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_a2ui_available",
            "a2ui_memory_add",
            "a2ui_memory_search",
        ],
    }


__all__ = [
    "is_a2ui_available",
    "a2ui_memory_add",
    "a2ui_memory_search",
    "a2ui_get_info",
]

if _A2UI_AVAILABLE:
    _logger.info("a2ui adapter configured")
else:
    _logger.debug("a2ui adapter not configured")
