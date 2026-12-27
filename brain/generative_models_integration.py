"""Generative Models integration for OKTIMAS.

Generative Models (unverified) [914] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Stability-AI/generative-models

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GENERATIVE_MODELS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENERATIVE_MODELS_ENDPOINT = _val
        break
_GENERATIVE_MODELS_AVAILABLE = bool(_GENERATIVE_MODELS_ENDPOINT)
_GENERATIVE_MODELS_IMPORT_ERROR = None if _GENERATIVE_MODELS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Generative Models adapter"
)


_logger = logging.getLogger("oktimas.generative_models")


def is_generative_models_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENERATIVE_MODELS_AVAILABLE


def generative_models_memory_add(text: str, namespace: str = "generative_models") -> str:
    """Store a note in the OKTIMAS memory layer under the Generative Models namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def generative_models_memory_search(query: str, namespace: str = "generative_models", k: int = 3) -> list:
    """Search OKTIMAS memory for Generative Models notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def generative_models_get_info() -> dict:
    """Return Generative Models integration info for discovery/registry."""
    return {
        "name": "Generative Models",
        "repo": "https://github.com/Stability-AI/generative-models",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENERATIVE_MODELS_AVAILABLE,
        "load_error": _GENERATIVE_MODELS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_generative_models_available",
            "generative_models_memory_add",
            "generative_models_memory_search",
        ],
    }


__all__ = [
    "is_generative_models_available",
    "generative_models_memory_add",
    "generative_models_memory_search",
    "generative_models_get_info",
]

if _GENERATIVE_MODELS_AVAILABLE:
    _logger.info("Generative Models adapter configured")
else:
    _logger.debug("Generative Models adapter not configured")
