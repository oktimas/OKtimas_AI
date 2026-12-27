"""valuecell integration for OKTIMAS.

valuecell (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/valuecell-ai/valuecell

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VALUECELL_URL',)
_VALUECELL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VALUECELL_ENDPOINT = _val
        break
_VALUECELL_AVAILABLE = bool(_VALUECELL_ENDPOINT)
_VALUECELL_IMPORT_ERROR = None if _VALUECELL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the valuecell adapter"
)


_logger = logging.getLogger("oktimas.valuecell")


def is_valuecell_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VALUECELL_AVAILABLE


def valuecell_memory_add(text: str, namespace: str = "valuecell") -> str:
    """Store a note in the OKTIMAS memory layer under the valuecell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def valuecell_memory_search(query: str, namespace: str = "valuecell", k: int = 3) -> list:
    """Search OKTIMAS memory for valuecell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def valuecell_get_info() -> dict:
    """Return valuecell integration info for discovery/registry."""
    return {
        "name": "valuecell",
        "repo": "https://github.com/valuecell-ai/valuecell",
        "license": "unverified",
        "kind": "adapter",
        "available": _VALUECELL_AVAILABLE,
        "load_error": _VALUECELL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_valuecell_available",
            "valuecell_memory_add",
            "valuecell_memory_search",
        ],
    }


__all__ = [
    "is_valuecell_available",
    "valuecell_memory_add",
    "valuecell_memory_search",
    "valuecell_get_info",
]

if _VALUECELL_AVAILABLE:
    _logger.info("valuecell adapter configured")
else:
    _logger.debug("valuecell adapter not configured")
