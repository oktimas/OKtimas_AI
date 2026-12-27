"""julia integration for OKTIMAS.

julia (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/julialang/julia

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JULIALANG_JULIA_URL',)
_JULIALANG_JULIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JULIALANG_JULIA_ENDPOINT = _val
        break
_JULIALANG_JULIA_AVAILABLE = bool(_JULIALANG_JULIA_ENDPOINT)
_JULIALANG_JULIA_IMPORT_ERROR = None if _JULIALANG_JULIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the julia adapter"
)


_logger = logging.getLogger("oktimas.julialang_julia")


def is_julialang_julia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JULIALANG_JULIA_AVAILABLE


def julialang_julia_memory_add(text: str, namespace: str = "julialang_julia") -> str:
    """Store a note in the OKTIMAS memory layer under the julia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def julialang_julia_memory_search(query: str, namespace: str = "julialang_julia", k: int = 3) -> list:
    """Search OKTIMAS memory for julia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def julialang_julia_get_info() -> dict:
    """Return julia integration info for discovery/registry."""
    return {
        "name": "julia",
        "repo": "https://github.com/julialang/julia",
        "license": "MIT",
        "kind": "adapter",
        "available": _JULIALANG_JULIA_AVAILABLE,
        "load_error": _JULIALANG_JULIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_julialang_julia_available",
            "julialang_julia_memory_add",
            "julialang_julia_memory_search",
        ],
    }


__all__ = [
    "is_julialang_julia_available",
    "julialang_julia_memory_add",
    "julialang_julia_memory_search",
    "julialang_julia_get_info",
]

if _JULIALANG_JULIA_AVAILABLE:
    _logger.info("julia adapter configured")
else:
    _logger.debug("julia adapter not configured")
