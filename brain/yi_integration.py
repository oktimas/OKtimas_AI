"""Yi integration for OKTIMAS.

Yi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/01-ai/yi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YI_URL',)
_YI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YI_ENDPOINT = _val
        break
_YI_AVAILABLE = bool(_YI_ENDPOINT)
_YI_IMPORT_ERROR = None if _YI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Yi adapter"
)


_logger = logging.getLogger("oktimas.yi")


def is_yi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YI_AVAILABLE


def yi_memory_add(text: str, namespace: str = "yi") -> str:
    """Store a note in the OKTIMAS memory layer under the Yi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yi_memory_search(query: str, namespace: str = "yi", k: int = 3) -> list:
    """Search OKTIMAS memory for Yi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yi_get_info() -> dict:
    """Return Yi integration info for discovery/registry."""
    return {
        "name": "Yi",
        "repo": "https://github.com/01-ai/yi",
        "license": "unverified",
        "kind": "adapter",
        "available": _YI_AVAILABLE,
        "load_error": _YI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yi_available",
            "yi_memory_add",
            "yi_memory_search",
        ],
    }


__all__ = [
    "is_yi_available",
    "yi_memory_add",
    "yi_memory_search",
    "yi_get_info",
]

if _YI_AVAILABLE:
    _logger.info("Yi adapter configured")
else:
    _logger.debug("Yi adapter not configured")
