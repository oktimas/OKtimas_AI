"""textual integration for OKTIMAS.

textual (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Textualize/textual

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TEXTUAL_URL',)
_TEXTUAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEXTUAL_ENDPOINT = _val
        break
_TEXTUAL_AVAILABLE = bool(_TEXTUAL_ENDPOINT)
_TEXTUAL_IMPORT_ERROR = None if _TEXTUAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the textual adapter"
)


_logger = logging.getLogger("oktimas.textual")


def is_textual_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEXTUAL_AVAILABLE


def textual_memory_add(text: str, namespace: str = "textual") -> str:
    """Store a note in the OKTIMAS memory layer under the textual namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def textual_memory_search(query: str, namespace: str = "textual", k: int = 3) -> list:
    """Search OKTIMAS memory for textual notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def textual_get_info() -> dict:
    """Return textual integration info for discovery/registry."""
    return {
        "name": "textual",
        "repo": "https://github.com/Textualize/textual",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEXTUAL_AVAILABLE,
        "load_error": _TEXTUAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_textual_available",
            "textual_memory_add",
            "textual_memory_search",
        ],
    }


__all__ = [
    "is_textual_available",
    "textual_memory_add",
    "textual_memory_search",
    "textual_get_info",
]

if _TEXTUAL_AVAILABLE:
    _logger.info("textual adapter configured")
else:
    _logger.debug("textual adapter not configured")
