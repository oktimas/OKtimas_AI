"""spaCy integration for OKTIMAS.

spaCy (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/explosion/spacy

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXPLOSION_SPACY_URL',)
_EXPLOSION_SPACY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXPLOSION_SPACY_ENDPOINT = _val
        break
_EXPLOSION_SPACY_AVAILABLE = bool(_EXPLOSION_SPACY_ENDPOINT)
_EXPLOSION_SPACY_IMPORT_ERROR = None if _EXPLOSION_SPACY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spaCy adapter"
)


_logger = logging.getLogger("oktimas.explosion_spacy")


def is_explosion_spacy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXPLOSION_SPACY_AVAILABLE


def explosion_spacy_memory_add(text: str, namespace: str = "explosion_spacy") -> str:
    """Store a note in the OKTIMAS memory layer under the spaCy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def explosion_spacy_memory_search(query: str, namespace: str = "explosion_spacy", k: int = 3) -> list:
    """Search OKTIMAS memory for spaCy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def explosion_spacy_get_info() -> dict:
    """Return spaCy integration info for discovery/registry."""
    return {
        "name": "spaCy",
        "repo": "https://github.com/explosion/spacy",
        "license": "MIT",
        "kind": "adapter",
        "available": _EXPLOSION_SPACY_AVAILABLE,
        "load_error": _EXPLOSION_SPACY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_explosion_spacy_available",
            "explosion_spacy_memory_add",
            "explosion_spacy_memory_search",
        ],
    }


__all__ = [
    "is_explosion_spacy_available",
    "explosion_spacy_memory_add",
    "explosion_spacy_memory_search",
    "explosion_spacy_get_info",
]

if _EXPLOSION_SPACY_AVAILABLE:
    _logger.info("spaCy adapter configured")
else:
    _logger.debug("spaCy adapter not configured")
