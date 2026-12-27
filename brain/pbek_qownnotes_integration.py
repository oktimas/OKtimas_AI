"""pbek/QOwnNotes integration for OKTIMAS.

pbek/QOwnNotes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pbek/QOwnNotes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PBEK_QOWNNOTES_URL',)
_PBEK_QOWNNOTES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PBEK_QOWNNOTES_ENDPOINT = _val
        break
_PBEK_QOWNNOTES_AVAILABLE = bool(_PBEK_QOWNNOTES_ENDPOINT)
_PBEK_QOWNNOTES_IMPORT_ERROR = None if _PBEK_QOWNNOTES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pbek/QOwnNotes adapter"
)


_logger = logging.getLogger("oktimas.pbek_qownnotes")


def is_pbek_qownnotes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PBEK_QOWNNOTES_AVAILABLE


def pbek_qownnotes_memory_add(text: str, namespace: str = "pbek_qownnotes") -> str:
    """Store a note in the OKTIMAS memory layer under the pbek/QOwnNotes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pbek_qownnotes_memory_search(query: str, namespace: str = "pbek_qownnotes", k: int = 3) -> list:
    """Search OKTIMAS memory for pbek/QOwnNotes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pbek_qownnotes_get_info() -> dict:
    """Return pbek/QOwnNotes integration info for discovery/registry."""
    return {
        "name": "pbek/QOwnNotes",
        "repo": "https://github.com/pbek/QOwnNotes",
        "license": "unverified",
        "kind": "adapter",
        "available": _PBEK_QOWNNOTES_AVAILABLE,
        "load_error": _PBEK_QOWNNOTES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pbek_qownnotes_available",
            "pbek_qownnotes_memory_add",
            "pbek_qownnotes_memory_search",
        ],
    }


__all__ = [
    "is_pbek_qownnotes_available",
    "pbek_qownnotes_memory_add",
    "pbek_qownnotes_memory_search",
    "pbek_qownnotes_get_info",
]

if _PBEK_QOWNNOTES_AVAILABLE:
    _logger.info("pbek/QOwnNotes adapter configured")
else:
    _logger.debug("pbek/QOwnNotes adapter not configured")
