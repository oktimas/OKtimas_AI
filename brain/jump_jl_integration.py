"""JuMP integration for OKTIMAS.

JuMP (unverified) [359] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jump-dev/JuMP.jl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JUMP_JL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JUMP_JL_ENDPOINT = _val
        break
_JUMP_JL_AVAILABLE = bool(_JUMP_JL_ENDPOINT)
_JUMP_JL_IMPORT_ERROR = None if _JUMP_JL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JuMP adapter"
)


_logger = logging.getLogger("oktimas.jump_jl")


def is_jump_jl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JUMP_JL_AVAILABLE


def jump_jl_memory_add(text: str, namespace: str = "jump_jl") -> str:
    """Store a note in the OKTIMAS memory layer under the JuMP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jump_jl_memory_search(query: str, namespace: str = "jump_jl", k: int = 3) -> list:
    """Search OKTIMAS memory for JuMP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jump_jl_get_info() -> dict:
    """Return JuMP integration info for discovery/registry."""
    return {
        "name": "JuMP",
        "repo": "https://github.com/jump-dev/JuMP.jl",
        "license": "unverified",
        "kind": "adapter",
        "available": _JUMP_JL_AVAILABLE,
        "load_error": _JUMP_JL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jump_jl_available",
            "jump_jl_memory_add",
            "jump_jl_memory_search",
        ],
    }


__all__ = [
    "is_jump_jl_available",
    "jump_jl_memory_add",
    "jump_jl_memory_search",
    "jump_jl_get_info",
]

if _JUMP_JL_AVAILABLE:
    _logger.info("JuMP adapter configured")
else:
    _logger.debug("JuMP adapter not configured")
