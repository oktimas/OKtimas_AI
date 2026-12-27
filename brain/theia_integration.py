"""theia integration for OKTIMAS.

theia (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclipse-theia/theia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THEIA_URL',)
_THEIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THEIA_ENDPOINT = _val
        break
_THEIA_AVAILABLE = bool(_THEIA_ENDPOINT)
_THEIA_IMPORT_ERROR = None if _THEIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the theia adapter"
)


_logger = logging.getLogger("oktimas.theia")


def is_theia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THEIA_AVAILABLE


def theia_memory_add(text: str, namespace: str = "theia") -> str:
    """Store a note in the OKTIMAS memory layer under the theia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def theia_memory_search(query: str, namespace: str = "theia", k: int = 3) -> list:
    """Search OKTIMAS memory for theia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def theia_get_info() -> dict:
    """Return theia integration info for discovery/registry."""
    return {
        "name": "theia",
        "repo": "https://github.com/eclipse-theia/theia",
        "license": "unverified",
        "kind": "adapter",
        "available": _THEIA_AVAILABLE,
        "load_error": _THEIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_theia_available",
            "theia_memory_add",
            "theia_memory_search",
        ],
    }


__all__ = [
    "is_theia_available",
    "theia_memory_add",
    "theia_memory_search",
    "theia_get_info",
]

if _THEIA_AVAILABLE:
    _logger.info("theia adapter configured")
else:
    _logger.debug("theia adapter not configured")
