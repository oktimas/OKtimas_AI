"""publiclab/PublicLab.Editor integration for OKTIMAS.

publiclab/PublicLab.Editor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/publiclab/PublicLab.Editor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PUBLICLAB_PUBLICLAB_EDITOR_URL',)
_PUBLICLAB_PUBLICLAB_EDITOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PUBLICLAB_PUBLICLAB_EDITOR_ENDPOINT = _val
        break
_PUBLICLAB_PUBLICLAB_EDITOR_AVAILABLE = bool(_PUBLICLAB_PUBLICLAB_EDITOR_ENDPOINT)
_PUBLICLAB_PUBLICLAB_EDITOR_IMPORT_ERROR = None if _PUBLICLAB_PUBLICLAB_EDITOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the publiclab/PublicLab.Editor adapter"
)


_logger = logging.getLogger("oktimas.publiclab_publiclab_editor")


def is_publiclab_publiclab_editor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PUBLICLAB_PUBLICLAB_EDITOR_AVAILABLE


def publiclab_publiclab_editor_memory_add(text: str, namespace: str = "publiclab_publiclab_editor") -> str:
    """Store a note in the OKTIMAS memory layer under the publiclab/PublicLab.Editor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def publiclab_publiclab_editor_memory_search(query: str, namespace: str = "publiclab_publiclab_editor", k: int = 3) -> list:
    """Search OKTIMAS memory for publiclab/PublicLab.Editor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def publiclab_publiclab_editor_get_info() -> dict:
    """Return publiclab/PublicLab.Editor integration info for discovery/registry."""
    return {
        "name": "publiclab/PublicLab.Editor",
        "repo": "https://github.com/publiclab/PublicLab.Editor",
        "license": "unverified",
        "kind": "adapter",
        "available": _PUBLICLAB_PUBLICLAB_EDITOR_AVAILABLE,
        "load_error": _PUBLICLAB_PUBLICLAB_EDITOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_publiclab_publiclab_editor_available",
            "publiclab_publiclab_editor_memory_add",
            "publiclab_publiclab_editor_memory_search",
        ],
    }


__all__ = [
    "is_publiclab_publiclab_editor_available",
    "publiclab_publiclab_editor_memory_add",
    "publiclab_publiclab_editor_memory_search",
    "publiclab_publiclab_editor_get_info",
]

if _PUBLICLAB_PUBLICLAB_EDITOR_AVAILABLE:
    _logger.info("publiclab/PublicLab.Editor adapter configured")
else:
    _logger.debug("publiclab/PublicLab.Editor adapter not configured")
