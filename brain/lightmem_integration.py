"""LightMem integration for OKTIMAS.

LightMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zjunlp/LightMem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTMEM_URL',)
_LIGHTMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTMEM_ENDPOINT = _val
        break
_LIGHTMEM_AVAILABLE = bool(_LIGHTMEM_ENDPOINT)
_LIGHTMEM_IMPORT_ERROR = None if _LIGHTMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LightMem adapter"
)


_logger = logging.getLogger("oktimas.lightmem")


def is_lightmem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTMEM_AVAILABLE


def lightmem_memory_add(text: str, namespace: str = "lightmem") -> str:
    """Store a note in the OKTIMAS memory layer under the LightMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightmem_memory_search(query: str, namespace: str = "lightmem", k: int = 3) -> list:
    """Search OKTIMAS memory for LightMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightmem_get_info() -> dict:
    """Return LightMem integration info for discovery/registry."""
    return {
        "name": "LightMem",
        "repo": "https://github.com/zjunlp/LightMem",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHTMEM_AVAILABLE,
        "load_error": _LIGHTMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightmem_available",
            "lightmem_memory_add",
            "lightmem_memory_search",
        ],
    }


__all__ = [
    "is_lightmem_available",
    "lightmem_memory_add",
    "lightmem_memory_search",
    "lightmem_get_info",
]

if _LIGHTMEM_AVAILABLE:
    _logger.info("LightMem adapter configured")
else:
    _logger.debug("LightMem adapter not configured")
