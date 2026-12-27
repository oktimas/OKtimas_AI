"""HeLa-Mem integration for OKTIMAS.

HeLa-Mem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/reinerbro/hela-mem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELA_MEM_URL',)
_HELA_MEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELA_MEM_ENDPOINT = _val
        break
_HELA_MEM_AVAILABLE = bool(_HELA_MEM_ENDPOINT)
_HELA_MEM_IMPORT_ERROR = None if _HELA_MEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HeLa-Mem adapter"
)


_logger = logging.getLogger("oktimas.hela_mem")


def is_hela_mem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELA_MEM_AVAILABLE


def hela_mem_memory_add(text: str, namespace: str = "hela_mem") -> str:
    """Store a note in the OKTIMAS memory layer under the HeLa-Mem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hela_mem_memory_search(query: str, namespace: str = "hela_mem", k: int = 3) -> list:
    """Search OKTIMAS memory for HeLa-Mem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hela_mem_get_info() -> dict:
    """Return HeLa-Mem integration info for discovery/registry."""
    return {
        "name": "HeLa-Mem",
        "repo": "https://github.com/reinerbro/hela-mem",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELA_MEM_AVAILABLE,
        "load_error": _HELA_MEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hela_mem_available",
            "hela_mem_memory_add",
            "hela_mem_memory_search",
        ],
    }


__all__ = [
    "is_hela_mem_available",
    "hela_mem_memory_add",
    "hela_mem_memory_search",
    "hela_mem_get_info",
]

if _HELA_MEM_AVAILABLE:
    _logger.info("HeLa-Mem adapter configured")
else:
    _logger.debug("HeLa-Mem adapter not configured")
