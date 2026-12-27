"""gophish/gophish integration for OKTIMAS.

gophish/gophish (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gophish/gophish

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOPHISH_GOPHISH_URL',)
_GOPHISH_GOPHISH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOPHISH_GOPHISH_ENDPOINT = _val
        break
_GOPHISH_GOPHISH_AVAILABLE = bool(_GOPHISH_GOPHISH_ENDPOINT)
_GOPHISH_GOPHISH_IMPORT_ERROR = None if _GOPHISH_GOPHISH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gophish/gophish adapter"
)


_logger = logging.getLogger("oktimas.gophish_gophish")


def is_gophish_gophish_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOPHISH_GOPHISH_AVAILABLE


def gophish_gophish_memory_add(text: str, namespace: str = "gophish_gophish") -> str:
    """Store a note in the OKTIMAS memory layer under the gophish/gophish namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gophish_gophish_memory_search(query: str, namespace: str = "gophish_gophish", k: int = 3) -> list:
    """Search OKTIMAS memory for gophish/gophish notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gophish_gophish_get_info() -> dict:
    """Return gophish/gophish integration info for discovery/registry."""
    return {
        "name": "gophish/gophish",
        "repo": "https://github.com/gophish/gophish",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOPHISH_GOPHISH_AVAILABLE,
        "load_error": _GOPHISH_GOPHISH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gophish_gophish_available",
            "gophish_gophish_memory_add",
            "gophish_gophish_memory_search",
        ],
    }


__all__ = [
    "is_gophish_gophish_available",
    "gophish_gophish_memory_add",
    "gophish_gophish_memory_search",
    "gophish_gophish_get_info",
]

if _GOPHISH_GOPHISH_AVAILABLE:
    _logger.info("gophish/gophish adapter configured")
else:
    _logger.debug("gophish/gophish adapter not configured")
