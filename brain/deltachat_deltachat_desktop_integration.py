"""deltachat/deltachat-desktop integration for OKTIMAS.

deltachat/deltachat-desktop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deltachat/deltachat-desktop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DELTACHAT_DELTACHAT_DESKTOP_URL',)
_DELTACHAT_DELTACHAT_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DELTACHAT_DELTACHAT_DESKTOP_ENDPOINT = _val
        break
_DELTACHAT_DELTACHAT_DESKTOP_AVAILABLE = bool(_DELTACHAT_DELTACHAT_DESKTOP_ENDPOINT)
_DELTACHAT_DELTACHAT_DESKTOP_IMPORT_ERROR = None if _DELTACHAT_DELTACHAT_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deltachat/deltachat-desktop adapter"
)


_logger = logging.getLogger("oktimas.deltachat_deltachat_desktop")


def is_deltachat_deltachat_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DELTACHAT_DELTACHAT_DESKTOP_AVAILABLE


def deltachat_deltachat_desktop_memory_add(text: str, namespace: str = "deltachat_deltachat_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the deltachat/deltachat-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deltachat_deltachat_desktop_memory_search(query: str, namespace: str = "deltachat_deltachat_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for deltachat/deltachat-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deltachat_deltachat_desktop_get_info() -> dict:
    """Return deltachat/deltachat-desktop integration info for discovery/registry."""
    return {
        "name": "deltachat/deltachat-desktop",
        "repo": "https://github.com/deltachat/deltachat-desktop",
        "license": "unverified",
        "kind": "adapter",
        "available": _DELTACHAT_DELTACHAT_DESKTOP_AVAILABLE,
        "load_error": _DELTACHAT_DELTACHAT_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deltachat_deltachat_desktop_available",
            "deltachat_deltachat_desktop_memory_add",
            "deltachat_deltachat_desktop_memory_search",
        ],
    }


__all__ = [
    "is_deltachat_deltachat_desktop_available",
    "deltachat_deltachat_desktop_memory_add",
    "deltachat_deltachat_desktop_memory_search",
    "deltachat_deltachat_desktop_get_info",
]

if _DELTACHAT_DELTACHAT_DESKTOP_AVAILABLE:
    _logger.info("deltachat/deltachat-desktop adapter configured")
else:
    _logger.debug("deltachat/deltachat-desktop adapter not configured")
