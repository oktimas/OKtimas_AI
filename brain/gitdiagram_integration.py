"""gitdiagram integration for OKTIMAS.

gitdiagram (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ahmedkhaleel2004/gitdiagram

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITDIAGRAM_URL',)
_GITDIAGRAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITDIAGRAM_ENDPOINT = _val
        break
_GITDIAGRAM_AVAILABLE = bool(_GITDIAGRAM_ENDPOINT)
_GITDIAGRAM_IMPORT_ERROR = None if _GITDIAGRAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gitdiagram adapter"
)


_logger = logging.getLogger("oktimas.gitdiagram")


def is_gitdiagram_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITDIAGRAM_AVAILABLE


def gitdiagram_memory_add(text: str, namespace: str = "gitdiagram") -> str:
    """Store a note in the OKTIMAS memory layer under the gitdiagram namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitdiagram_memory_search(query: str, namespace: str = "gitdiagram", k: int = 3) -> list:
    """Search OKTIMAS memory for gitdiagram notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitdiagram_get_info() -> dict:
    """Return gitdiagram integration info for discovery/registry."""
    return {
        "name": "gitdiagram",
        "repo": "https://github.com/ahmedkhaleel2004/gitdiagram",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITDIAGRAM_AVAILABLE,
        "load_error": _GITDIAGRAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gitdiagram_available",
            "gitdiagram_memory_add",
            "gitdiagram_memory_search",
        ],
    }


__all__ = [
    "is_gitdiagram_available",
    "gitdiagram_memory_add",
    "gitdiagram_memory_search",
    "gitdiagram_get_info",
]

if _GITDIAGRAM_AVAILABLE:
    _logger.info("gitdiagram adapter configured")
else:
    _logger.debug("gitdiagram adapter not configured")
