"""Model2Vec integration for OKTIMAS.

Model2Vec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/minishlab/model2vec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODEL2VEC_URL',)
_MODEL2VEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODEL2VEC_ENDPOINT = _val
        break
_MODEL2VEC_AVAILABLE = bool(_MODEL2VEC_ENDPOINT)
_MODEL2VEC_IMPORT_ERROR = None if _MODEL2VEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Model2Vec adapter"
)


_logger = logging.getLogger("oktimas.model2vec")


def is_model2vec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODEL2VEC_AVAILABLE


def model2vec_memory_add(text: str, namespace: str = "model2vec") -> str:
    """Store a note in the OKTIMAS memory layer under the Model2Vec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def model2vec_memory_search(query: str, namespace: str = "model2vec", k: int = 3) -> list:
    """Search OKTIMAS memory for Model2Vec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def model2vec_get_info() -> dict:
    """Return Model2Vec integration info for discovery/registry."""
    return {
        "name": "Model2Vec",
        "repo": "https://github.com/minishlab/model2vec",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODEL2VEC_AVAILABLE,
        "load_error": _MODEL2VEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_model2vec_available",
            "model2vec_memory_add",
            "model2vec_memory_search",
        ],
    }


__all__ = [
    "is_model2vec_available",
    "model2vec_memory_add",
    "model2vec_memory_search",
    "model2vec_get_info",
]

if _MODEL2VEC_AVAILABLE:
    _logger.info("Model2Vec adapter configured")
else:
    _logger.debug("Model2Vec adapter not configured")
