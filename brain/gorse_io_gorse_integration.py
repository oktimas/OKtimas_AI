"""gorse-io/gorse integration for OKTIMAS.

gorse-io/gorse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gorse-io/gorse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GORSE_IO_GORSE_URL',)
_GORSE_IO_GORSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GORSE_IO_GORSE_ENDPOINT = _val
        break
_GORSE_IO_GORSE_AVAILABLE = bool(_GORSE_IO_GORSE_ENDPOINT)
_GORSE_IO_GORSE_IMPORT_ERROR = None if _GORSE_IO_GORSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gorse-io/gorse adapter"
)


_logger = logging.getLogger("oktimas.gorse_io_gorse")


def is_gorse_io_gorse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GORSE_IO_GORSE_AVAILABLE


def gorse_io_gorse_memory_add(text: str, namespace: str = "gorse_io_gorse") -> str:
    """Store a note in the OKTIMAS memory layer under the gorse-io/gorse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gorse_io_gorse_memory_search(query: str, namespace: str = "gorse_io_gorse", k: int = 3) -> list:
    """Search OKTIMAS memory for gorse-io/gorse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gorse_io_gorse_get_info() -> dict:
    """Return gorse-io/gorse integration info for discovery/registry."""
    return {
        "name": "gorse-io/gorse",
        "repo": "https://github.com/gorse-io/gorse",
        "license": "unverified",
        "kind": "adapter",
        "available": _GORSE_IO_GORSE_AVAILABLE,
        "load_error": _GORSE_IO_GORSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gorse_io_gorse_available",
            "gorse_io_gorse_memory_add",
            "gorse_io_gorse_memory_search",
        ],
    }


__all__ = [
    "is_gorse_io_gorse_available",
    "gorse_io_gorse_memory_add",
    "gorse_io_gorse_memory_search",
    "gorse_io_gorse_get_info",
]

if _GORSE_IO_GORSE_AVAILABLE:
    _logger.info("gorse-io/gorse adapter configured")
else:
    _logger.debug("gorse-io/gorse adapter not configured")
