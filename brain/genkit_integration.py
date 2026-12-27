"""Genkit integration for OKTIMAS.

Genkit (Apache-2.0) [B48] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firebase/genkit

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENKIT_URL',)
_GENKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENKIT_ENDPOINT = _val
        break
_GENKIT_AVAILABLE = bool(_GENKIT_ENDPOINT)
_GENKIT_IMPORT_ERROR = None if _GENKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Genkit adapter"
)


_logger = logging.getLogger("oktimas.genkit")


def is_genkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENKIT_AVAILABLE


def genkit_memory_add(text: str, namespace: str = "genkit") -> str:
    """Store a note in the OKTIMAS memory layer under the Genkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genkit_memory_search(query: str, namespace: str = "genkit", k: int = 3) -> list:
    """Search OKTIMAS memory for Genkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genkit_get_info() -> dict:
    """Return Genkit integration info for discovery/registry."""
    return {
        "name": "Genkit",
        "repo": "https://github.com/firebase/genkit",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GENKIT_AVAILABLE,
        "load_error": _GENKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genkit_available",
            "genkit_memory_add",
            "genkit_memory_search",
        ],
    }


__all__ = [
    "is_genkit_available",
    "genkit_memory_add",
    "genkit_memory_search",
    "genkit_get_info",
]

if _GENKIT_AVAILABLE:
    _logger.info("Genkit adapter configured")
else:
    _logger.debug("Genkit adapter not configured")
