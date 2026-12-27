"""lllyasviel/Fooocus integration for OKTIMAS.

lllyasviel/Fooocus (GPL-3.0) [1648] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lllyasviel/Fooocus

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOOOCUS_URL',)
_FOOOCUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOOOCUS_ENDPOINT = _val
        break
_FOOOCUS_AVAILABLE = bool(_FOOOCUS_ENDPOINT)
_FOOOCUS_IMPORT_ERROR = None if _FOOOCUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lllyasviel/Fooocus adapter"
)


_logger = logging.getLogger("oktimas.fooocus")


def is_fooocus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOOOCUS_AVAILABLE


def fooocus_memory_add(text: str, namespace: str = "fooocus") -> str:
    """Store a note in the OKTIMAS memory layer under the lllyasviel/Fooocus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fooocus_memory_search(query: str, namespace: str = "fooocus", k: int = 3) -> list:
    """Search OKTIMAS memory for lllyasviel/Fooocus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fooocus_get_info() -> dict:
    """Return lllyasviel/Fooocus integration info for discovery/registry."""
    return {
        "name": "lllyasviel/Fooocus",
        "repo": "https://github.com/lllyasviel/Fooocus",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _FOOOCUS_AVAILABLE,
        "load_error": _FOOOCUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fooocus_available",
            "fooocus_memory_add",
            "fooocus_memory_search",
        ],
    }


__all__ = [
    "is_fooocus_available",
    "fooocus_memory_add",
    "fooocus_memory_search",
    "fooocus_get_info",
]

if _FOOOCUS_AVAILABLE:
    _logger.info("lllyasviel/Fooocus adapter configured")
else:
    _logger.debug("lllyasviel/Fooocus adapter not configured")
