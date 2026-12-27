"""Boring Semantic Layer integration for OKTIMAS.

Boring Semantic Layer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/boringdata/boring-semantic-layer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BORING_SEMANTIC_LAYER_URL',)
_BORING_SEMANTIC_LAYER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BORING_SEMANTIC_LAYER_ENDPOINT = _val
        break
_BORING_SEMANTIC_LAYER_AVAILABLE = bool(_BORING_SEMANTIC_LAYER_ENDPOINT)
_BORING_SEMANTIC_LAYER_IMPORT_ERROR = None if _BORING_SEMANTIC_LAYER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Boring Semantic Layer adapter"
)


_logger = logging.getLogger("oktimas.boring_semantic_layer")


def is_boring_semantic_layer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BORING_SEMANTIC_LAYER_AVAILABLE


def boring_semantic_layer_memory_add(text: str, namespace: str = "boring_semantic_layer") -> str:
    """Store a note in the OKTIMAS memory layer under the Boring Semantic Layer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boring_semantic_layer_memory_search(query: str, namespace: str = "boring_semantic_layer", k: int = 3) -> list:
    """Search OKTIMAS memory for Boring Semantic Layer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boring_semantic_layer_get_info() -> dict:
    """Return Boring Semantic Layer integration info for discovery/registry."""
    return {
        "name": "Boring Semantic Layer",
        "repo": "https://github.com/boringdata/boring-semantic-layer",
        "license": "unverified",
        "kind": "adapter",
        "available": _BORING_SEMANTIC_LAYER_AVAILABLE,
        "load_error": _BORING_SEMANTIC_LAYER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_boring_semantic_layer_available",
            "boring_semantic_layer_memory_add",
            "boring_semantic_layer_memory_search",
        ],
    }


__all__ = [
    "is_boring_semantic_layer_available",
    "boring_semantic_layer_memory_add",
    "boring_semantic_layer_memory_search",
    "boring_semantic_layer_get_info",
]

if _BORING_SEMANTIC_LAYER_AVAILABLE:
    _logger.info("Boring Semantic Layer adapter configured")
else:
    _logger.debug("Boring Semantic Layer adapter not configured")
