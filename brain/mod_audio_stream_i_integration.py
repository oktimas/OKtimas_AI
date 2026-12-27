"""mod_audio_stream integration for OKTIMAS.

mod_audio_stream (AGPL-3.0) [48] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amigniter/mod_audio_stream

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOD_AUDIO_STREAM_I_URL',)
_MOD_AUDIO_STREAM_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOD_AUDIO_STREAM_I_ENDPOINT = _val
        break
_MOD_AUDIO_STREAM_I_AVAILABLE = bool(_MOD_AUDIO_STREAM_I_ENDPOINT)
_MOD_AUDIO_STREAM_I_IMPORT_ERROR = None if _MOD_AUDIO_STREAM_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mod_audio_stream adapter"
)


_logger = logging.getLogger("oktimas.mod_audio_stream_i")


def is_mod_audio_stream_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOD_AUDIO_STREAM_I_AVAILABLE


def mod_audio_stream_i_memory_add(text: str, namespace: str = "mod_audio_stream_i") -> str:
    """Store a note in the OKTIMAS memory layer under the mod_audio_stream namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mod_audio_stream_i_memory_search(query: str, namespace: str = "mod_audio_stream_i", k: int = 3) -> list:
    """Search OKTIMAS memory for mod_audio_stream notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mod_audio_stream_i_get_info() -> dict:
    """Return mod_audio_stream integration info for discovery/registry."""
    return {
        "name": "mod_audio_stream",
        "repo": "https://github.com/amigniter/mod_audio_stream",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _MOD_AUDIO_STREAM_I_AVAILABLE,
        "load_error": _MOD_AUDIO_STREAM_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mod_audio_stream_i_available",
            "mod_audio_stream_i_memory_add",
            "mod_audio_stream_i_memory_search",
        ],
    }


__all__ = [
    "is_mod_audio_stream_i_available",
    "mod_audio_stream_i_memory_add",
    "mod_audio_stream_i_memory_search",
    "mod_audio_stream_i_get_info",
]

if _MOD_AUDIO_STREAM_I_AVAILABLE:
    _logger.info("mod_audio_stream adapter configured")
else:
    _logger.debug("mod_audio_stream adapter not configured")
