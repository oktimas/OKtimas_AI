"""AudioGPT integration for OKTIMAS.

AudioGPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aigc-audio/audiogpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUDIOGPT_URL',)
_AUDIOGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUDIOGPT_ENDPOINT = _val
        break
_AUDIOGPT_AVAILABLE = bool(_AUDIOGPT_ENDPOINT)
_AUDIOGPT_IMPORT_ERROR = None if _AUDIOGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AudioGPT adapter"
)


_logger = logging.getLogger("oktimas.audiogpt")


def is_audiogpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUDIOGPT_AVAILABLE


def audiogpt_memory_add(text: str, namespace: str = "audiogpt") -> str:
    """Store a note in the OKTIMAS memory layer under the AudioGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def audiogpt_memory_search(query: str, namespace: str = "audiogpt", k: int = 3) -> list:
    """Search OKTIMAS memory for AudioGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def audiogpt_get_info() -> dict:
    """Return AudioGPT integration info for discovery/registry."""
    return {
        "name": "AudioGPT",
        "repo": "https://github.com/aigc-audio/audiogpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUDIOGPT_AVAILABLE,
        "load_error": _AUDIOGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_audiogpt_available",
            "audiogpt_memory_add",
            "audiogpt_memory_search",
        ],
    }


__all__ = [
    "is_audiogpt_available",
    "audiogpt_memory_add",
    "audiogpt_memory_search",
    "audiogpt_get_info",
]

if _AUDIOGPT_AVAILABLE:
    _logger.info("AudioGPT adapter configured")
else:
    _logger.debug("AudioGPT adapter not configured")
