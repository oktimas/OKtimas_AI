"""Step-Audio integration for OKTIMAS.

Step-Audio (unverified) [203] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stepfun-ai/Step-Audio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STEP_AUDIO_URL',)
_STEP_AUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEP_AUDIO_ENDPOINT = _val
        break
_STEP_AUDIO_AVAILABLE = bool(_STEP_AUDIO_ENDPOINT)
_STEP_AUDIO_IMPORT_ERROR = None if _STEP_AUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Step-Audio adapter"
)


_logger = logging.getLogger("oktimas.step_audio")


def is_step_audio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEP_AUDIO_AVAILABLE


def step_audio_memory_add(text: str, namespace: str = "step_audio") -> str:
    """Store a note in the OKTIMAS memory layer under the Step-Audio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def step_audio_memory_search(query: str, namespace: str = "step_audio", k: int = 3) -> list:
    """Search OKTIMAS memory for Step-Audio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def step_audio_get_info() -> dict:
    """Return Step-Audio integration info for discovery/registry."""
    return {
        "name": "Step-Audio",
        "repo": "https://github.com/stepfun-ai/Step-Audio",
        "license": "unverified",
        "kind": "adapter",
        "available": _STEP_AUDIO_AVAILABLE,
        "load_error": _STEP_AUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_step_audio_available",
            "step_audio_memory_add",
            "step_audio_memory_search",
        ],
    }


__all__ = [
    "is_step_audio_available",
    "step_audio_memory_add",
    "step_audio_memory_search",
    "step_audio_get_info",
]

if _STEP_AUDIO_AVAILABLE:
    _logger.info("Step-Audio adapter configured")
else:
    _logger.debug("Step-Audio adapter not configured")
