"""NUKnightLab/StoryMapJS integration for OKTIMAS.

NUKnightLab/StoryMapJS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NUKnightLab/StoryMapJS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUKNIGHTLAB_STORYMAPJS_URL',)
_NUKNIGHTLAB_STORYMAPJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUKNIGHTLAB_STORYMAPJS_ENDPOINT = _val
        break
_NUKNIGHTLAB_STORYMAPJS_AVAILABLE = bool(_NUKNIGHTLAB_STORYMAPJS_ENDPOINT)
_NUKNIGHTLAB_STORYMAPJS_IMPORT_ERROR = None if _NUKNIGHTLAB_STORYMAPJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NUKnightLab/StoryMapJS adapter"
)


_logger = logging.getLogger("oktimas.nuknightlab_storymapjs")


def is_nuknightlab_storymapjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUKNIGHTLAB_STORYMAPJS_AVAILABLE


def nuknightlab_storymapjs_memory_add(text: str, namespace: str = "nuknightlab_storymapjs") -> str:
    """Store a note in the OKTIMAS memory layer under the NUKnightLab/StoryMapJS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuknightlab_storymapjs_memory_search(query: str, namespace: str = "nuknightlab_storymapjs", k: int = 3) -> list:
    """Search OKTIMAS memory for NUKnightLab/StoryMapJS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuknightlab_storymapjs_get_info() -> dict:
    """Return NUKnightLab/StoryMapJS integration info for discovery/registry."""
    return {
        "name": "NUKnightLab/StoryMapJS",
        "repo": "https://github.com/NUKnightLab/StoryMapJS",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUKNIGHTLAB_STORYMAPJS_AVAILABLE,
        "load_error": _NUKNIGHTLAB_STORYMAPJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuknightlab_storymapjs_available",
            "nuknightlab_storymapjs_memory_add",
            "nuknightlab_storymapjs_memory_search",
        ],
    }


__all__ = [
    "is_nuknightlab_storymapjs_available",
    "nuknightlab_storymapjs_memory_add",
    "nuknightlab_storymapjs_memory_search",
    "nuknightlab_storymapjs_get_info",
]

if _NUKNIGHTLAB_STORYMAPJS_AVAILABLE:
    _logger.info("NUKnightLab/StoryMapJS adapter configured")
else:
    _logger.debug("NUKnightLab/StoryMapJS adapter not configured")
