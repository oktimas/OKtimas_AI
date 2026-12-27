"""gollum/gollum integration for OKTIMAS.

gollum/gollum (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gollum/gollum

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOLLUM_GOLLUM_URL',)
_GOLLUM_GOLLUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOLLUM_GOLLUM_ENDPOINT = _val
        break
_GOLLUM_GOLLUM_AVAILABLE = bool(_GOLLUM_GOLLUM_ENDPOINT)
_GOLLUM_GOLLUM_IMPORT_ERROR = None if _GOLLUM_GOLLUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gollum/gollum adapter"
)


_logger = logging.getLogger("oktimas.gollum_gollum")


def is_gollum_gollum_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOLLUM_GOLLUM_AVAILABLE


def gollum_gollum_memory_add(text: str, namespace: str = "gollum_gollum") -> str:
    """Store a note in the OKTIMAS memory layer under the gollum/gollum namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gollum_gollum_memory_search(query: str, namespace: str = "gollum_gollum", k: int = 3) -> list:
    """Search OKTIMAS memory for gollum/gollum notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gollum_gollum_get_info() -> dict:
    """Return gollum/gollum integration info for discovery/registry."""
    return {
        "name": "gollum/gollum",
        "repo": "https://github.com/gollum/gollum",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOLLUM_GOLLUM_AVAILABLE,
        "load_error": _GOLLUM_GOLLUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gollum_gollum_available",
            "gollum_gollum_memory_add",
            "gollum_gollum_memory_search",
        ],
    }


__all__ = [
    "is_gollum_gollum_available",
    "gollum_gollum_memory_add",
    "gollum_gollum_memory_search",
    "gollum_gollum_get_info",
]

if _GOLLUM_GOLLUM_AVAILABLE:
    _logger.info("gollum/gollum adapter configured")
else:
    _logger.debug("gollum/gollum adapter not configured")
