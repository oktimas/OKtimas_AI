"""AP2 integration for OKTIMAS.

AP2 (unverified) [483] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-agentic-commerce/AP2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AP2_URL',)
_AP2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AP2_ENDPOINT = _val
        break
_AP2_AVAILABLE = bool(_AP2_ENDPOINT)
_AP2_IMPORT_ERROR = None if _AP2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AP2 adapter"
)


_logger = logging.getLogger("oktimas.ap2")


def is_ap2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AP2_AVAILABLE


def ap2_memory_add(text: str, namespace: str = "ap2") -> str:
    """Store a note in the OKTIMAS memory layer under the AP2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ap2_memory_search(query: str, namespace: str = "ap2", k: int = 3) -> list:
    """Search OKTIMAS memory for AP2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ap2_get_info() -> dict:
    """Return AP2 integration info for discovery/registry."""
    return {
        "name": "AP2",
        "repo": "https://github.com/google-agentic-commerce/AP2",
        "license": "unverified",
        "kind": "adapter",
        "available": _AP2_AVAILABLE,
        "load_error": _AP2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ap2_available",
            "ap2_memory_add",
            "ap2_memory_search",
        ],
    }


__all__ = [
    "is_ap2_available",
    "ap2_memory_add",
    "ap2_memory_search",
    "ap2_get_info",
]

if _AP2_AVAILABLE:
    _logger.info("AP2 adapter configured")
else:
    _logger.debug("AP2 adapter not configured")
