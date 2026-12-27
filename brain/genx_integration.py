"""GenX integration for OKTIMAS.

GenX (unverified) [823] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GenXProject/GenX.jl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GENX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENX_ENDPOINT = _val
        break
_GENX_AVAILABLE = bool(_GENX_ENDPOINT)
_GENX_IMPORT_ERROR = None if _GENX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GenX adapter"
)


_logger = logging.getLogger("oktimas.genx")


def is_genx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENX_AVAILABLE


def genx_memory_add(text: str, namespace: str = "genx") -> str:
    """Store a note in the OKTIMAS memory layer under the GenX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genx_memory_search(query: str, namespace: str = "genx", k: int = 3) -> list:
    """Search OKTIMAS memory for GenX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genx_get_info() -> dict:
    """Return GenX integration info for discovery/registry."""
    return {
        "name": "GenX",
        "repo": "https://github.com/GenXProject/GenX.jl",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENX_AVAILABLE,
        "load_error": _GENX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genx_available",
            "genx_memory_add",
            "genx_memory_search",
        ],
    }


__all__ = [
    "is_genx_available",
    "genx_memory_add",
    "genx_memory_search",
    "genx_get_info",
]

if _GENX_AVAILABLE:
    _logger.info("GenX adapter configured")
else:
    _logger.debug("GenX adapter not configured")
