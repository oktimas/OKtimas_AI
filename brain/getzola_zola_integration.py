"""getzola/zola integration for OKTIMAS.

getzola/zola (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getzola/zola

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETZOLA_ZOLA_URL',)
_GETZOLA_ZOLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETZOLA_ZOLA_ENDPOINT = _val
        break
_GETZOLA_ZOLA_AVAILABLE = bool(_GETZOLA_ZOLA_ENDPOINT)
_GETZOLA_ZOLA_IMPORT_ERROR = None if _GETZOLA_ZOLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the getzola/zola adapter"
)


_logger = logging.getLogger("oktimas.getzola_zola")


def is_getzola_zola_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETZOLA_ZOLA_AVAILABLE


def getzola_zola_memory_add(text: str, namespace: str = "getzola_zola") -> str:
    """Store a note in the OKTIMAS memory layer under the getzola/zola namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getzola_zola_memory_search(query: str, namespace: str = "getzola_zola", k: int = 3) -> list:
    """Search OKTIMAS memory for getzola/zola notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getzola_zola_get_info() -> dict:
    """Return getzola/zola integration info for discovery/registry."""
    return {
        "name": "getzola/zola",
        "repo": "https://github.com/getzola/zola",
        "license": "unverified",
        "kind": "adapter",
        "available": _GETZOLA_ZOLA_AVAILABLE,
        "load_error": _GETZOLA_ZOLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getzola_zola_available",
            "getzola_zola_memory_add",
            "getzola_zola_memory_search",
        ],
    }


__all__ = [
    "is_getzola_zola_available",
    "getzola_zola_memory_add",
    "getzola_zola_memory_search",
    "getzola_zola_get_info",
]

if _GETZOLA_ZOLA_AVAILABLE:
    _logger.info("getzola/zola adapter configured")
else:
    _logger.debug("getzola/zola adapter not configured")
