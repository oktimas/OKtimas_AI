"""gumroad integration for OKTIMAS.

gumroad (unverified) [1615] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gumroad/gumroad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GUMROAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUMROAD_ENDPOINT = _val
        break
_GUMROAD_AVAILABLE = bool(_GUMROAD_ENDPOINT)
_GUMROAD_IMPORT_ERROR = None if _GUMROAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gumroad adapter"
)


_logger = logging.getLogger("oktimas.gumroad")


def is_gumroad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUMROAD_AVAILABLE


def gumroad_memory_add(text: str, namespace: str = "gumroad") -> str:
    """Store a note in the OKTIMAS memory layer under the gumroad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gumroad_memory_search(query: str, namespace: str = "gumroad", k: int = 3) -> list:
    """Search OKTIMAS memory for gumroad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gumroad_get_info() -> dict:
    """Return gumroad integration info for discovery/registry."""
    return {
        "name": "gumroad",
        "repo": "https://github.com/gumroad/gumroad",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUMROAD_AVAILABLE,
        "load_error": _GUMROAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gumroad_available",
            "gumroad_memory_add",
            "gumroad_memory_search",
        ],
    }


__all__ = [
    "is_gumroad_available",
    "gumroad_memory_add",
    "gumroad_memory_search",
    "gumroad_get_info",
]

if _GUMROAD_AVAILABLE:
    _logger.info("gumroad adapter configured")
else:
    _logger.debug("gumroad adapter not configured")
