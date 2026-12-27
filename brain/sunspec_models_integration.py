"""sunspec/models integration for OKTIMAS.

sunspec/models (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sunspec/models

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUNSPEC_MODELS_URL',)
_SUNSPEC_MODELS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUNSPEC_MODELS_ENDPOINT = _val
        break
_SUNSPEC_MODELS_AVAILABLE = bool(_SUNSPEC_MODELS_ENDPOINT)
_SUNSPEC_MODELS_IMPORT_ERROR = None if _SUNSPEC_MODELS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sunspec/models adapter"
)


_logger = logging.getLogger("oktimas.sunspec_models")


def is_sunspec_models_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUNSPEC_MODELS_AVAILABLE


def sunspec_models_memory_add(text: str, namespace: str = "sunspec_models") -> str:
    """Store a note in the OKTIMAS memory layer under the sunspec/models namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sunspec_models_memory_search(query: str, namespace: str = "sunspec_models", k: int = 3) -> list:
    """Search OKTIMAS memory for sunspec/models notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sunspec_models_get_info() -> dict:
    """Return sunspec/models integration info for discovery/registry."""
    return {
        "name": "sunspec/models",
        "repo": "https://github.com/sunspec/models",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUNSPEC_MODELS_AVAILABLE,
        "load_error": _SUNSPEC_MODELS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sunspec_models_available",
            "sunspec_models_memory_add",
            "sunspec_models_memory_search",
        ],
    }


__all__ = [
    "is_sunspec_models_available",
    "sunspec_models_memory_add",
    "sunspec_models_memory_search",
    "sunspec_models_get_info",
]

if _SUNSPEC_MODELS_AVAILABLE:
    _logger.info("sunspec/models adapter configured")
else:
    _logger.debug("sunspec/models adapter not configured")
