"""Helsinki-NLP/Opus-MT integration for OKTIMAS.

Helsinki-NLP/Opus-MT (unverified) [1110] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Helsinki-NLP/Opus-MT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPUS_MT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPUS_MT_ENDPOINT = _val
        break
_OPUS_MT_AVAILABLE = bool(_OPUS_MT_ENDPOINT)
_OPUS_MT_IMPORT_ERROR = None if _OPUS_MT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Helsinki-NLP/Opus-MT adapter"
)


_logger = logging.getLogger("oktimas.opus_mt")


def is_opus_mt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPUS_MT_AVAILABLE


def opus_mt_memory_add(text: str, namespace: str = "opus_mt") -> str:
    """Store a note in the OKTIMAS memory layer under the Helsinki-NLP/Opus-MT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opus_mt_memory_search(query: str, namespace: str = "opus_mt", k: int = 3) -> list:
    """Search OKTIMAS memory for Helsinki-NLP/Opus-MT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opus_mt_get_info() -> dict:
    """Return Helsinki-NLP/Opus-MT integration info for discovery/registry."""
    return {
        "name": "Helsinki-NLP/Opus-MT",
        "repo": "https://github.com/Helsinki-NLP/Opus-MT",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPUS_MT_AVAILABLE,
        "load_error": _OPUS_MT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opus_mt_available",
            "opus_mt_memory_add",
            "opus_mt_memory_search",
        ],
    }


__all__ = [
    "is_opus_mt_available",
    "opus_mt_memory_add",
    "opus_mt_memory_search",
    "opus_mt_get_info",
]

if _OPUS_MT_AVAILABLE:
    _logger.info("Helsinki-NLP/Opus-MT adapter configured")
else:
    _logger.debug("Helsinki-NLP/Opus-MT adapter not configured")
