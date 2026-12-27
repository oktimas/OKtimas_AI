"""camel integration for OKTIMAS.

camel (Apache-2.0) [13] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camel-ai/camel

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAMEL_H_URL',)
_CAMEL_H_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAMEL_H_ENDPOINT = _val
        break
_CAMEL_H_AVAILABLE = bool(_CAMEL_H_ENDPOINT)
_CAMEL_H_IMPORT_ERROR = None if _CAMEL_H_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the camel adapter"
)


_logger = logging.getLogger("oktimas.camel_h")


def is_camel_h_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAMEL_H_AVAILABLE


def camel_h_memory_add(text: str, namespace: str = "camel_h") -> str:
    """Store a note in the OKTIMAS memory layer under the camel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def camel_h_memory_search(query: str, namespace: str = "camel_h", k: int = 3) -> list:
    """Search OKTIMAS memory for camel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def camel_h_get_info() -> dict:
    """Return camel integration info for discovery/registry."""
    return {
        "name": "camel",
        "repo": "https://github.com/camel-ai/camel",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CAMEL_H_AVAILABLE,
        "load_error": _CAMEL_H_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_camel_h_available",
            "camel_h_memory_add",
            "camel_h_memory_search",
        ],
    }


__all__ = [
    "is_camel_h_available",
    "camel_h_memory_add",
    "camel_h_memory_search",
    "camel_h_get_info",
]

if _CAMEL_H_AVAILABLE:
    _logger.info("camel adapter configured")
else:
    _logger.debug("camel adapter not configured")
