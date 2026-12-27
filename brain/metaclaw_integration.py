"""MetaClaw integration for OKTIMAS.

MetaClaw (MIT) [100] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiming-lab/MetaClaw

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METACLAW_URL',)
_METACLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METACLAW_ENDPOINT = _val
        break
_METACLAW_AVAILABLE = bool(_METACLAW_ENDPOINT)
_METACLAW_IMPORT_ERROR = None if _METACLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MetaClaw adapter"
)


_logger = logging.getLogger("oktimas.metaclaw")


def is_metaclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METACLAW_AVAILABLE


def metaclaw_memory_add(text: str, namespace: str = "metaclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the MetaClaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metaclaw_memory_search(query: str, namespace: str = "metaclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for MetaClaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metaclaw_get_info() -> dict:
    """Return MetaClaw integration info for discovery/registry."""
    return {
        "name": "MetaClaw",
        "repo": "https://github.com/aiming-lab/MetaClaw",
        "license": "MIT",
        "kind": "adapter",
        "available": _METACLAW_AVAILABLE,
        "load_error": _METACLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metaclaw_available",
            "metaclaw_memory_add",
            "metaclaw_memory_search",
        ],
    }


__all__ = [
    "is_metaclaw_available",
    "metaclaw_memory_add",
    "metaclaw_memory_search",
    "metaclaw_get_info",
]

if _METACLAW_AVAILABLE:
    _logger.info("MetaClaw adapter configured")
else:
    _logger.debug("MetaClaw adapter not configured")
