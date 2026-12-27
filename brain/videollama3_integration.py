"""DAMO-NLP-SG/VideoLLaMA3 integration for OKTIMAS.

DAMO-NLP-SG/VideoLLaMA3 (unverified) [1094] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DAMO-NLP-SG/VideoLLaMA3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VIDEOLLAMA3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDEOLLAMA3_ENDPOINT = _val
        break
_VIDEOLLAMA3_AVAILABLE = bool(_VIDEOLLAMA3_ENDPOINT)
_VIDEOLLAMA3_IMPORT_ERROR = None if _VIDEOLLAMA3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DAMO-NLP-SG/VideoLLaMA3 adapter"
)


_logger = logging.getLogger("oktimas.videollama3")


def is_videollama3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDEOLLAMA3_AVAILABLE


def videollama3_memory_add(text: str, namespace: str = "videollama3") -> str:
    """Store a note in the OKTIMAS memory layer under the DAMO-NLP-SG/VideoLLaMA3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def videollama3_memory_search(query: str, namespace: str = "videollama3", k: int = 3) -> list:
    """Search OKTIMAS memory for DAMO-NLP-SG/VideoLLaMA3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def videollama3_get_info() -> dict:
    """Return DAMO-NLP-SG/VideoLLaMA3 integration info for discovery/registry."""
    return {
        "name": "DAMO-NLP-SG/VideoLLaMA3",
        "repo": "https://github.com/DAMO-NLP-SG/VideoLLaMA3",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIDEOLLAMA3_AVAILABLE,
        "load_error": _VIDEOLLAMA3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_videollama3_available",
            "videollama3_memory_add",
            "videollama3_memory_search",
        ],
    }


__all__ = [
    "is_videollama3_available",
    "videollama3_memory_add",
    "videollama3_memory_search",
    "videollama3_get_info",
]

if _VIDEOLLAMA3_AVAILABLE:
    _logger.info("DAMO-NLP-SG/VideoLLaMA3 adapter configured")
else:
    _logger.debug("DAMO-NLP-SG/VideoLLaMA3 adapter not configured")
