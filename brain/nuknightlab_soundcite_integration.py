"""NUKnightLab/SoundCite integration for OKTIMAS.

NUKnightLab/SoundCite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NUKnightLab/SoundCite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUKNIGHTLAB_SOUNDCITE_URL',)
_NUKNIGHTLAB_SOUNDCITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUKNIGHTLAB_SOUNDCITE_ENDPOINT = _val
        break
_NUKNIGHTLAB_SOUNDCITE_AVAILABLE = bool(_NUKNIGHTLAB_SOUNDCITE_ENDPOINT)
_NUKNIGHTLAB_SOUNDCITE_IMPORT_ERROR = None if _NUKNIGHTLAB_SOUNDCITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NUKnightLab/SoundCite adapter"
)


_logger = logging.getLogger("oktimas.nuknightlab_soundcite")


def is_nuknightlab_soundcite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUKNIGHTLAB_SOUNDCITE_AVAILABLE


def nuknightlab_soundcite_memory_add(text: str, namespace: str = "nuknightlab_soundcite") -> str:
    """Store a note in the OKTIMAS memory layer under the NUKnightLab/SoundCite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuknightlab_soundcite_memory_search(query: str, namespace: str = "nuknightlab_soundcite", k: int = 3) -> list:
    """Search OKTIMAS memory for NUKnightLab/SoundCite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuknightlab_soundcite_get_info() -> dict:
    """Return NUKnightLab/SoundCite integration info for discovery/registry."""
    return {
        "name": "NUKnightLab/SoundCite",
        "repo": "https://github.com/NUKnightLab/SoundCite",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUKNIGHTLAB_SOUNDCITE_AVAILABLE,
        "load_error": _NUKNIGHTLAB_SOUNDCITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuknightlab_soundcite_available",
            "nuknightlab_soundcite_memory_add",
            "nuknightlab_soundcite_memory_search",
        ],
    }


__all__ = [
    "is_nuknightlab_soundcite_available",
    "nuknightlab_soundcite_memory_add",
    "nuknightlab_soundcite_memory_search",
    "nuknightlab_soundcite_get_info",
]

if _NUKNIGHTLAB_SOUNDCITE_AVAILABLE:
    _logger.info("NUKnightLab/SoundCite adapter configured")
else:
    _logger.debug("NUKnightLab/SoundCite adapter not configured")
