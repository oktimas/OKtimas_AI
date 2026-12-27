"""silero-models integration for OKTIMAS.

silero-models (NOASSERTION) [73] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snakers4/silero-models

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SILERO_MODELS_URL',)
_SILERO_MODELS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SILERO_MODELS_ENDPOINT = _val
        break
_SILERO_MODELS_AVAILABLE = bool(_SILERO_MODELS_ENDPOINT)
_SILERO_MODELS_IMPORT_ERROR = None if _SILERO_MODELS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the silero-models adapter"
)


_logger = logging.getLogger("oktimas.silero_models")


def is_silero_models_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SILERO_MODELS_AVAILABLE


def silero_models_memory_add(text: str, namespace: str = "silero_models") -> str:
    """Store a note in the OKTIMAS memory layer under the silero-models namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def silero_models_memory_search(query: str, namespace: str = "silero_models", k: int = 3) -> list:
    """Search OKTIMAS memory for silero-models notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def silero_models_get_info() -> dict:
    """Return silero-models integration info for discovery/registry."""
    return {
        "name": "silero-models",
        "repo": "https://github.com/snakers4/silero-models",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SILERO_MODELS_AVAILABLE,
        "load_error": _SILERO_MODELS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_silero_models_available",
            "silero_models_memory_add",
            "silero_models_memory_search",
        ],
    }


__all__ = [
    "is_silero_models_available",
    "silero_models_memory_add",
    "silero_models_memory_search",
    "silero_models_get_info",
]

if _SILERO_MODELS_AVAILABLE:
    _logger.info("silero-models adapter configured")
else:
    _logger.debug("silero-models adapter not configured")
