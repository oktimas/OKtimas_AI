"""oh-my-hermes integration for OKTIMAS.

oh-my-hermes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rlaope/oh-my-hermes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OH_MY_HERMES_URL',)
_OH_MY_HERMES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OH_MY_HERMES_ENDPOINT = _val
        break
_OH_MY_HERMES_AVAILABLE = bool(_OH_MY_HERMES_ENDPOINT)
_OH_MY_HERMES_IMPORT_ERROR = None if _OH_MY_HERMES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oh-my-hermes adapter"
)


_logger = logging.getLogger("oktimas.oh_my_hermes")


def is_oh_my_hermes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OH_MY_HERMES_AVAILABLE


def oh_my_hermes_memory_add(text: str, namespace: str = "oh_my_hermes") -> str:
    """Store a note in the OKTIMAS memory layer under the oh-my-hermes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oh_my_hermes_memory_search(query: str, namespace: str = "oh_my_hermes", k: int = 3) -> list:
    """Search OKTIMAS memory for oh-my-hermes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oh_my_hermes_get_info() -> dict:
    """Return oh-my-hermes integration info for discovery/registry."""
    return {
        "name": "oh-my-hermes",
        "repo": "https://github.com/rlaope/oh-my-hermes",
        "license": "unverified",
        "kind": "adapter",
        "available": _OH_MY_HERMES_AVAILABLE,
        "load_error": _OH_MY_HERMES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oh_my_hermes_available",
            "oh_my_hermes_memory_add",
            "oh_my_hermes_memory_search",
        ],
    }


__all__ = [
    "is_oh_my_hermes_available",
    "oh_my_hermes_memory_add",
    "oh_my_hermes_memory_search",
    "oh_my_hermes_get_info",
]

if _OH_MY_HERMES_AVAILABLE:
    _logger.info("oh-my-hermes adapter configured")
else:
    _logger.debug("oh-my-hermes adapter not configured")
