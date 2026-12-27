"""IndexTTS integration for OKTIMAS.

IndexTTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/index-tts/index-tts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INDEXTTS_URL',)
_INDEXTTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INDEXTTS_ENDPOINT = _val
        break
_INDEXTTS_AVAILABLE = bool(_INDEXTTS_ENDPOINT)
_INDEXTTS_IMPORT_ERROR = None if _INDEXTTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the IndexTTS adapter"
)


_logger = logging.getLogger("oktimas.indextts")


def is_indextts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INDEXTTS_AVAILABLE


def indextts_memory_add(text: str, namespace: str = "indextts") -> str:
    """Store a note in the OKTIMAS memory layer under the IndexTTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def indextts_memory_search(query: str, namespace: str = "indextts", k: int = 3) -> list:
    """Search OKTIMAS memory for IndexTTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def indextts_get_info() -> dict:
    """Return IndexTTS integration info for discovery/registry."""
    return {
        "name": "IndexTTS",
        "repo": "https://github.com/index-tts/index-tts",
        "license": "unverified",
        "kind": "adapter",
        "available": _INDEXTTS_AVAILABLE,
        "load_error": _INDEXTTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_indextts_available",
            "indextts_memory_add",
            "indextts_memory_search",
        ],
    }


__all__ = [
    "is_indextts_available",
    "indextts_memory_add",
    "indextts_memory_search",
    "indextts_get_info",
]

if _INDEXTTS_AVAILABLE:
    _logger.info("IndexTTS adapter configured")
else:
    _logger.debug("IndexTTS adapter not configured")
