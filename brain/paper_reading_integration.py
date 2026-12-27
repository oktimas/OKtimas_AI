"""paper-reading integration for OKTIMAS.

paper-reading (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mli/paper-reading

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAPER_READING_URL',)
_PAPER_READING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPER_READING_ENDPOINT = _val
        break
_PAPER_READING_AVAILABLE = bool(_PAPER_READING_ENDPOINT)
_PAPER_READING_IMPORT_ERROR = None if _PAPER_READING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the paper-reading adapter"
)


_logger = logging.getLogger("oktimas.paper_reading")


def is_paper_reading_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPER_READING_AVAILABLE


def paper_reading_memory_add(text: str, namespace: str = "paper_reading") -> str:
    """Store a note in the OKTIMAS memory layer under the paper-reading namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paper_reading_memory_search(query: str, namespace: str = "paper_reading", k: int = 3) -> list:
    """Search OKTIMAS memory for paper-reading notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paper_reading_get_info() -> dict:
    """Return paper-reading integration info for discovery/registry."""
    return {
        "name": "paper-reading",
        "repo": "https://github.com/mli/paper-reading",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAPER_READING_AVAILABLE,
        "load_error": _PAPER_READING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paper_reading_available",
            "paper_reading_memory_add",
            "paper_reading_memory_search",
        ],
    }


__all__ = [
    "is_paper_reading_available",
    "paper_reading_memory_add",
    "paper_reading_memory_search",
    "paper_reading_get_info",
]

if _PAPER_READING_AVAILABLE:
    _logger.info("paper-reading adapter configured")
else:
    _logger.debug("paper-reading adapter not configured")
