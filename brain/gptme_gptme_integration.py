"""gptme integration for OKTIMAS.

gptme (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gptme/gptme

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPTME_GPTME_URL',)
_GPTME_GPTME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPTME_GPTME_ENDPOINT = _val
        break
_GPTME_GPTME_AVAILABLE = bool(_GPTME_GPTME_ENDPOINT)
_GPTME_GPTME_IMPORT_ERROR = None if _GPTME_GPTME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gptme adapter"
)


_logger = logging.getLogger("oktimas.gptme_gptme")


def is_gptme_gptme_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPTME_GPTME_AVAILABLE


def gptme_gptme_memory_add(text: str, namespace: str = "gptme_gptme") -> str:
    """Store a note in the OKTIMAS memory layer under the gptme namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptme_gptme_memory_search(query: str, namespace: str = "gptme_gptme", k: int = 3) -> list:
    """Search OKTIMAS memory for gptme notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptme_gptme_get_info() -> dict:
    """Return gptme integration info for discovery/registry."""
    return {
        "name": "gptme",
        "repo": "https://github.com/gptme/gptme",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPTME_GPTME_AVAILABLE,
        "load_error": _GPTME_GPTME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gptme_gptme_available",
            "gptme_gptme_memory_add",
            "gptme_gptme_memory_search",
        ],
    }


__all__ = [
    "is_gptme_gptme_available",
    "gptme_gptme_memory_add",
    "gptme_gptme_memory_search",
    "gptme_gptme_get_info",
]

if _GPTME_GPTME_AVAILABLE:
    _logger.info("gptme adapter configured")
else:
    _logger.debug("gptme adapter not configured")
