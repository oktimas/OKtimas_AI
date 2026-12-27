"""wikipedia2vec/wikipedia2vec integration for OKTIMAS.

wikipedia2vec/wikipedia2vec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wikipedia2vec/wikipedia2vec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIKIPEDIA2VEC_WIKIPEDIA2VEC_URL',)
_WIKIPEDIA2VEC_WIKIPEDIA2VEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIKIPEDIA2VEC_WIKIPEDIA2VEC_ENDPOINT = _val
        break
_WIKIPEDIA2VEC_WIKIPEDIA2VEC_AVAILABLE = bool(_WIKIPEDIA2VEC_WIKIPEDIA2VEC_ENDPOINT)
_WIKIPEDIA2VEC_WIKIPEDIA2VEC_IMPORT_ERROR = None if _WIKIPEDIA2VEC_WIKIPEDIA2VEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wikipedia2vec/wikipedia2vec adapter"
)


_logger = logging.getLogger("oktimas.wikipedia2vec_wikipedia2vec")


def is_wikipedia2vec_wikipedia2vec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIKIPEDIA2VEC_WIKIPEDIA2VEC_AVAILABLE


def wikipedia2vec_wikipedia2vec_memory_add(text: str, namespace: str = "wikipedia2vec_wikipedia2vec") -> str:
    """Store a note in the OKTIMAS memory layer under the wikipedia2vec/wikipedia2vec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wikipedia2vec_wikipedia2vec_memory_search(query: str, namespace: str = "wikipedia2vec_wikipedia2vec", k: int = 3) -> list:
    """Search OKTIMAS memory for wikipedia2vec/wikipedia2vec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wikipedia2vec_wikipedia2vec_get_info() -> dict:
    """Return wikipedia2vec/wikipedia2vec integration info for discovery/registry."""
    return {
        "name": "wikipedia2vec/wikipedia2vec",
        "repo": "https://github.com/wikipedia2vec/wikipedia2vec",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIKIPEDIA2VEC_WIKIPEDIA2VEC_AVAILABLE,
        "load_error": _WIKIPEDIA2VEC_WIKIPEDIA2VEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wikipedia2vec_wikipedia2vec_available",
            "wikipedia2vec_wikipedia2vec_memory_add",
            "wikipedia2vec_wikipedia2vec_memory_search",
        ],
    }


__all__ = [
    "is_wikipedia2vec_wikipedia2vec_available",
    "wikipedia2vec_wikipedia2vec_memory_add",
    "wikipedia2vec_wikipedia2vec_memory_search",
    "wikipedia2vec_wikipedia2vec_get_info",
]

if _WIKIPEDIA2VEC_WIKIPEDIA2VEC_AVAILABLE:
    _logger.info("wikipedia2vec/wikipedia2vec adapter configured")
else:
    _logger.debug("wikipedia2vec/wikipedia2vec adapter not configured")
