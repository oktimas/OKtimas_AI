"""facebookresearch/audiocraft integration for OKTIMAS.

facebookresearch/audiocraft (MIT) [1640] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/audiocraft

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUDIOCRAFT_URL',)
_AUDIOCRAFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUDIOCRAFT_ENDPOINT = _val
        break
_AUDIOCRAFT_AVAILABLE = bool(_AUDIOCRAFT_ENDPOINT)
_AUDIOCRAFT_IMPORT_ERROR = None if _AUDIOCRAFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the facebookresearch/audiocraft adapter"
)


_logger = logging.getLogger("oktimas.audiocraft")


def is_audiocraft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUDIOCRAFT_AVAILABLE


def audiocraft_memory_add(text: str, namespace: str = "audiocraft") -> str:
    """Store a note in the OKTIMAS memory layer under the facebookresearch/audiocraft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def audiocraft_memory_search(query: str, namespace: str = "audiocraft", k: int = 3) -> list:
    """Search OKTIMAS memory for facebookresearch/audiocraft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def audiocraft_get_info() -> dict:
    """Return facebookresearch/audiocraft integration info for discovery/registry."""
    return {
        "name": "facebookresearch/audiocraft",
        "repo": "https://github.com/facebookresearch/audiocraft",
        "license": "MIT",
        "kind": "adapter",
        "available": _AUDIOCRAFT_AVAILABLE,
        "load_error": _AUDIOCRAFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_audiocraft_available",
            "audiocraft_memory_add",
            "audiocraft_memory_search",
        ],
    }


__all__ = [
    "is_audiocraft_available",
    "audiocraft_memory_add",
    "audiocraft_memory_search",
    "audiocraft_get_info",
]

if _AUDIOCRAFT_AVAILABLE:
    _logger.info("facebookresearch/audiocraft adapter configured")
else:
    _logger.debug("facebookresearch/audiocraft adapter not configured")
