"""langextract integration for OKTIMAS.

langextract (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/langextract

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGEXTRACT_URL',)
_LANGEXTRACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGEXTRACT_ENDPOINT = _val
        break
_LANGEXTRACT_AVAILABLE = bool(_LANGEXTRACT_ENDPOINT)
_LANGEXTRACT_IMPORT_ERROR = None if _LANGEXTRACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the langextract adapter"
)


_logger = logging.getLogger("oktimas.langextract")


def is_langextract_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGEXTRACT_AVAILABLE


def langextract_memory_add(text: str, namespace: str = "langextract") -> str:
    """Store a note in the OKTIMAS memory layer under the langextract namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langextract_memory_search(query: str, namespace: str = "langextract", k: int = 3) -> list:
    """Search OKTIMAS memory for langextract notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langextract_get_info() -> dict:
    """Return langextract integration info for discovery/registry."""
    return {
        "name": "langextract",
        "repo": "https://github.com/google/langextract",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGEXTRACT_AVAILABLE,
        "load_error": _LANGEXTRACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_langextract_available",
            "langextract_memory_add",
            "langextract_memory_search",
        ],
    }


__all__ = [
    "is_langextract_available",
    "langextract_memory_add",
    "langextract_memory_search",
    "langextract_get_info",
]

if _LANGEXTRACT_AVAILABLE:
    _logger.info("langextract adapter configured")
else:
    _logger.debug("langextract adapter not configured")
