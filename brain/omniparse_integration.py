"""omniparse integration for OKTIMAS.

omniparse (GPL-3.0) [55] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/adithya-s-k/omniparse

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMNIPARSE_URL',)
_OMNIPARSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIPARSE_ENDPOINT = _val
        break
_OMNIPARSE_AVAILABLE = bool(_OMNIPARSE_ENDPOINT)
_OMNIPARSE_IMPORT_ERROR = None if _OMNIPARSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the omniparse adapter"
)


_logger = logging.getLogger("oktimas.omniparse")


def is_omniparse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIPARSE_AVAILABLE


def omniparse_memory_add(text: str, namespace: str = "omniparse") -> str:
    """Store a note in the OKTIMAS memory layer under the omniparse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omniparse_memory_search(query: str, namespace: str = "omniparse", k: int = 3) -> list:
    """Search OKTIMAS memory for omniparse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omniparse_get_info() -> dict:
    """Return omniparse integration info for discovery/registry."""
    return {
        "name": "omniparse",
        "repo": "https://github.com/adithya-s-k/omniparse",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _OMNIPARSE_AVAILABLE,
        "load_error": _OMNIPARSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omniparse_available",
            "omniparse_memory_add",
            "omniparse_memory_search",
        ],
    }


__all__ = [
    "is_omniparse_available",
    "omniparse_memory_add",
    "omniparse_memory_search",
    "omniparse_get_info",
]

if _OMNIPARSE_AVAILABLE:
    _logger.info("omniparse adapter configured")
else:
    _logger.debug("omniparse adapter not configured")
