"""editor integration for OKTIMAS.

editor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pascalorg/editor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EDITOR_URL',)
_EDITOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EDITOR_ENDPOINT = _val
        break
_EDITOR_AVAILABLE = bool(_EDITOR_ENDPOINT)
_EDITOR_IMPORT_ERROR = None if _EDITOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the editor adapter"
)


_logger = logging.getLogger("oktimas.editor")


def is_editor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EDITOR_AVAILABLE


def editor_memory_add(text: str, namespace: str = "editor") -> str:
    """Store a note in the OKTIMAS memory layer under the editor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def editor_memory_search(query: str, namespace: str = "editor", k: int = 3) -> list:
    """Search OKTIMAS memory for editor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def editor_get_info() -> dict:
    """Return editor integration info for discovery/registry."""
    return {
        "name": "editor",
        "repo": "https://github.com/pascalorg/editor",
        "license": "unverified",
        "kind": "adapter",
        "available": _EDITOR_AVAILABLE,
        "load_error": _EDITOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_editor_available",
            "editor_memory_add",
            "editor_memory_search",
        ],
    }


__all__ = [
    "is_editor_available",
    "editor_memory_add",
    "editor_memory_search",
    "editor_get_info",
]

if _EDITOR_AVAILABLE:
    _logger.info("editor adapter configured")
else:
    _logger.debug("editor adapter not configured")
