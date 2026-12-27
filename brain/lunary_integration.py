"""Lunary integration for OKTIMAS.

Lunary (Apache-2.0) [B238] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lunary-ai/lunary

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LUNARY_BASE_URL',)
_LUNARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LUNARY_ENDPOINT = _val
        break
_LUNARY_AVAILABLE = bool(_LUNARY_ENDPOINT)
_LUNARY_IMPORT_ERROR = None if _LUNARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lunary adapter"
)


_logger = logging.getLogger("oktimas.lunary")


def is_lunary_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LUNARY_AVAILABLE


def lunary_memory_add(text: str, namespace: str = "lunary") -> str:
    """Store a note in the OKTIMAS memory layer under the Lunary namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lunary_memory_search(query: str, namespace: str = "lunary", k: int = 3) -> list:
    """Search OKTIMAS memory for Lunary notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lunary_get_info() -> dict:
    """Return Lunary integration info for discovery/registry."""
    return {
        "name": "Lunary",
        "repo": "https://github.com/lunary-ai/lunary",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LUNARY_AVAILABLE,
        "load_error": _LUNARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lunary_available",
            "lunary_memory_add",
            "lunary_memory_search",
        ],
    }


__all__ = [
    "is_lunary_available",
    "lunary_memory_add",
    "lunary_memory_search",
    "lunary_get_info",
]

if _LUNARY_AVAILABLE:
    _logger.info("Lunary adapter configured")
else:
    _logger.debug("Lunary adapter not configured")
