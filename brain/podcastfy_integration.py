"""Podcastfy integration for OKTIMAS.

Podcastfy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/souzatharsis/podcastfy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PODCASTFY_URL',)
_PODCASTFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PODCASTFY_ENDPOINT = _val
        break
_PODCASTFY_AVAILABLE = bool(_PODCASTFY_ENDPOINT)
_PODCASTFY_IMPORT_ERROR = None if _PODCASTFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Podcastfy adapter"
)


_logger = logging.getLogger("oktimas.podcastfy")


def is_podcastfy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PODCASTFY_AVAILABLE


def podcastfy_memory_add(text: str, namespace: str = "podcastfy") -> str:
    """Store a note in the OKTIMAS memory layer under the Podcastfy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def podcastfy_memory_search(query: str, namespace: str = "podcastfy", k: int = 3) -> list:
    """Search OKTIMAS memory for Podcastfy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def podcastfy_get_info() -> dict:
    """Return Podcastfy integration info for discovery/registry."""
    return {
        "name": "Podcastfy",
        "repo": "https://github.com/souzatharsis/podcastfy",
        "license": "unverified",
        "kind": "adapter",
        "available": _PODCASTFY_AVAILABLE,
        "load_error": _PODCASTFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_podcastfy_available",
            "podcastfy_memory_add",
            "podcastfy_memory_search",
        ],
    }


__all__ = [
    "is_podcastfy_available",
    "podcastfy_memory_add",
    "podcastfy_memory_search",
    "podcastfy_get_info",
]

if _PODCASTFY_AVAILABLE:
    _logger.info("Podcastfy adapter configured")
else:
    _logger.debug("Podcastfy adapter not configured")
