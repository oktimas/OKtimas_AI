"""Scrapling integration for OKTIMAS.

Scrapling (license BSD-3-Clause) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/d4vinci/scrapling

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('D4VINCI_SCRAPLING_URL',)
_D4VINCI_SCRAPLING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _D4VINCI_SCRAPLING_ENDPOINT = _val
        break
_D4VINCI_SCRAPLING_AVAILABLE = bool(_D4VINCI_SCRAPLING_ENDPOINT)
_D4VINCI_SCRAPLING_IMPORT_ERROR = None if _D4VINCI_SCRAPLING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Scrapling adapter"
)


_logger = logging.getLogger("oktimas.d4vinci_scrapling")


def is_d4vinci_scrapling_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _D4VINCI_SCRAPLING_AVAILABLE


def d4vinci_scrapling_memory_add(text: str, namespace: str = "d4vinci_scrapling") -> str:
    """Store a note in the OKTIMAS memory layer under the Scrapling namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def d4vinci_scrapling_memory_search(query: str, namespace: str = "d4vinci_scrapling", k: int = 3) -> list:
    """Search OKTIMAS memory for Scrapling notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def d4vinci_scrapling_get_info() -> dict:
    """Return Scrapling integration info for discovery/registry."""
    return {
        "name": "Scrapling",
        "repo": "https://github.com/d4vinci/scrapling",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _D4VINCI_SCRAPLING_AVAILABLE,
        "load_error": _D4VINCI_SCRAPLING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_d4vinci_scrapling_available",
            "d4vinci_scrapling_memory_add",
            "d4vinci_scrapling_memory_search",
        ],
    }


__all__ = [
    "is_d4vinci_scrapling_available",
    "d4vinci_scrapling_memory_add",
    "d4vinci_scrapling_memory_search",
    "d4vinci_scrapling_get_info",
]

if _D4VINCI_SCRAPLING_AVAILABLE:
    _logger.info("Scrapling adapter configured")
else:
    _logger.debug("Scrapling adapter not configured")
