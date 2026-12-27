"""NUKnightLab/JuxtaposeJS integration for OKTIMAS.

NUKnightLab/JuxtaposeJS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NUKnightLab/JuxtaposeJS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUKNIGHTLAB_JUXTAPOSEJS_URL',)
_NUKNIGHTLAB_JUXTAPOSEJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUKNIGHTLAB_JUXTAPOSEJS_ENDPOINT = _val
        break
_NUKNIGHTLAB_JUXTAPOSEJS_AVAILABLE = bool(_NUKNIGHTLAB_JUXTAPOSEJS_ENDPOINT)
_NUKNIGHTLAB_JUXTAPOSEJS_IMPORT_ERROR = None if _NUKNIGHTLAB_JUXTAPOSEJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NUKnightLab/JuxtaposeJS adapter"
)


_logger = logging.getLogger("oktimas.nuknightlab_juxtaposejs")


def is_nuknightlab_juxtaposejs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUKNIGHTLAB_JUXTAPOSEJS_AVAILABLE


def nuknightlab_juxtaposejs_memory_add(text: str, namespace: str = "nuknightlab_juxtaposejs") -> str:
    """Store a note in the OKTIMAS memory layer under the NUKnightLab/JuxtaposeJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuknightlab_juxtaposejs_memory_search(query: str, namespace: str = "nuknightlab_juxtaposejs", k: int = 3) -> list:
    """Search OKTIMAS memory for NUKnightLab/JuxtaposeJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuknightlab_juxtaposejs_get_info() -> dict:
    """Return NUKnightLab/JuxtaposeJS integration info for discovery/registry."""
    return {
        "name": "NUKnightLab/JuxtaposeJS",
        "repo": "https://github.com/NUKnightLab/JuxtaposeJS",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUKNIGHTLAB_JUXTAPOSEJS_AVAILABLE,
        "load_error": _NUKNIGHTLAB_JUXTAPOSEJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuknightlab_juxtaposejs_available",
            "nuknightlab_juxtaposejs_memory_add",
            "nuknightlab_juxtaposejs_memory_search",
        ],
    }


__all__ = [
    "is_nuknightlab_juxtaposejs_available",
    "nuknightlab_juxtaposejs_memory_add",
    "nuknightlab_juxtaposejs_memory_search",
    "nuknightlab_juxtaposejs_get_info",
]

if _NUKNIGHTLAB_JUXTAPOSEJS_AVAILABLE:
    _logger.info("NUKnightLab/JuxtaposeJS adapter configured")
else:
    _logger.debug("NUKnightLab/JuxtaposeJS adapter not configured")
