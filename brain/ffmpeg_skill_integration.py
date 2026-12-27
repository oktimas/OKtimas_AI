"""ffmpeg-skill integration for OKTIMAS.

ffmpeg-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kajisho5/ffmpeg-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FFMPEG_SKILL_URL',)
_FFMPEG_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FFMPEG_SKILL_ENDPOINT = _val
        break
_FFMPEG_SKILL_AVAILABLE = bool(_FFMPEG_SKILL_ENDPOINT)
_FFMPEG_SKILL_IMPORT_ERROR = None if _FFMPEG_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ffmpeg-skill adapter"
)


_logger = logging.getLogger("oktimas.ffmpeg_skill")


def is_ffmpeg_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FFMPEG_SKILL_AVAILABLE


def ffmpeg_skill_memory_add(text: str, namespace: str = "ffmpeg_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the ffmpeg-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ffmpeg_skill_memory_search(query: str, namespace: str = "ffmpeg_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for ffmpeg-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ffmpeg_skill_get_info() -> dict:
    """Return ffmpeg-skill integration info for discovery/registry."""
    return {
        "name": "ffmpeg-skill",
        "repo": "https://github.com/kajisho5/ffmpeg-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _FFMPEG_SKILL_AVAILABLE,
        "load_error": _FFMPEG_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ffmpeg_skill_available",
            "ffmpeg_skill_memory_add",
            "ffmpeg_skill_memory_search",
        ],
    }


__all__ = [
    "is_ffmpeg_skill_available",
    "ffmpeg_skill_memory_add",
    "ffmpeg_skill_memory_search",
    "ffmpeg_skill_get_info",
]

if _FFMPEG_SKILL_AVAILABLE:
    _logger.info("ffmpeg-skill adapter configured")
else:
    _logger.debug("ffmpeg-skill adapter not configured")
