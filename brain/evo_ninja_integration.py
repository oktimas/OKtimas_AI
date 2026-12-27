"""evo.ninja integration for OKTIMAS.

evo.ninja (MIT) [63] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentcoinorg/evo.ninja

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVO_NINJA_URL',)
_EVO_NINJA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVO_NINJA_ENDPOINT = _val
        break
_EVO_NINJA_AVAILABLE = bool(_EVO_NINJA_ENDPOINT)
_EVO_NINJA_IMPORT_ERROR = None if _EVO_NINJA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evo.ninja adapter"
)


_logger = logging.getLogger("oktimas.evo_ninja")


def is_evo_ninja_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVO_NINJA_AVAILABLE


def evo_ninja_memory_add(text: str, namespace: str = "evo_ninja") -> str:
    """Store a note in the OKTIMAS memory layer under the evo.ninja namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evo_ninja_memory_search(query: str, namespace: str = "evo_ninja", k: int = 3) -> list:
    """Search OKTIMAS memory for evo.ninja notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evo_ninja_get_info() -> dict:
    """Return evo.ninja integration info for discovery/registry."""
    return {
        "name": "evo.ninja",
        "repo": "https://github.com/agentcoinorg/evo.ninja",
        "license": "MIT",
        "kind": "adapter",
        "available": _EVO_NINJA_AVAILABLE,
        "load_error": _EVO_NINJA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evo_ninja_available",
            "evo_ninja_memory_add",
            "evo_ninja_memory_search",
        ],
    }


__all__ = [
    "is_evo_ninja_available",
    "evo_ninja_memory_add",
    "evo_ninja_memory_search",
    "evo_ninja_get_info",
]

if _EVO_NINJA_AVAILABLE:
    _logger.info("evo.ninja adapter configured")
else:
    _logger.debug("evo.ninja adapter not configured")
