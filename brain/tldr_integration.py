"""tldr integration for OKTIMAS.

tldr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tldr-pages/tldr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TLDR_URL',)
_TLDR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TLDR_ENDPOINT = _val
        break
_TLDR_AVAILABLE = bool(_TLDR_ENDPOINT)
_TLDR_IMPORT_ERROR = None if _TLDR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tldr adapter"
)


_logger = logging.getLogger("oktimas.tldr")


def is_tldr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TLDR_AVAILABLE


def tldr_memory_add(text: str, namespace: str = "tldr") -> str:
    """Store a note in the OKTIMAS memory layer under the tldr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tldr_memory_search(query: str, namespace: str = "tldr", k: int = 3) -> list:
    """Search OKTIMAS memory for tldr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tldr_get_info() -> dict:
    """Return tldr integration info for discovery/registry."""
    return {
        "name": "tldr",
        "repo": "https://github.com/tldr-pages/tldr",
        "license": "unverified",
        "kind": "adapter",
        "available": _TLDR_AVAILABLE,
        "load_error": _TLDR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tldr_available",
            "tldr_memory_add",
            "tldr_memory_search",
        ],
    }


__all__ = [
    "is_tldr_available",
    "tldr_memory_add",
    "tldr_memory_search",
    "tldr_get_info",
]

if _TLDR_AVAILABLE:
    _logger.info("tldr adapter configured")
else:
    _logger.debug("tldr adapter not configured")
