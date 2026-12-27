"""gitui integration for OKTIMAS.

gitui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gitui-org/gitui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITUI_URL',)
_GITUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITUI_ENDPOINT = _val
        break
_GITUI_AVAILABLE = bool(_GITUI_ENDPOINT)
_GITUI_IMPORT_ERROR = None if _GITUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gitui adapter"
)


_logger = logging.getLogger("oktimas.gitui")


def is_gitui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITUI_AVAILABLE


def gitui_memory_add(text: str, namespace: str = "gitui") -> str:
    """Store a note in the OKTIMAS memory layer under the gitui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitui_memory_search(query: str, namespace: str = "gitui", k: int = 3) -> list:
    """Search OKTIMAS memory for gitui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitui_get_info() -> dict:
    """Return gitui integration info for discovery/registry."""
    return {
        "name": "gitui",
        "repo": "https://github.com/gitui-org/gitui",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITUI_AVAILABLE,
        "load_error": _GITUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gitui_available",
            "gitui_memory_add",
            "gitui_memory_search",
        ],
    }


__all__ = [
    "is_gitui_available",
    "gitui_memory_add",
    "gitui_memory_search",
    "gitui_get_info",
]

if _GITUI_AVAILABLE:
    _logger.info("gitui adapter configured")
else:
    _logger.debug("gitui adapter not configured")
