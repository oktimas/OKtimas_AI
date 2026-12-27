"""ML-NLP integration for OKTIMAS.

ML-NLP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NLP-LOVE/ML-NLP

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ML_NLP_URL',)
_ML_NLP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ML_NLP_ENDPOINT = _val
        break
_ML_NLP_AVAILABLE = bool(_ML_NLP_ENDPOINT)
_ML_NLP_IMPORT_ERROR = None if _ML_NLP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ML-NLP adapter"
)


_logger = logging.getLogger("oktimas.ml_nlp")


def is_ml_nlp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ML_NLP_AVAILABLE


def ml_nlp_memory_add(text: str, namespace: str = "ml_nlp") -> str:
    """Store a note in the OKTIMAS memory layer under the ML-NLP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ml_nlp_memory_search(query: str, namespace: str = "ml_nlp", k: int = 3) -> list:
    """Search OKTIMAS memory for ML-NLP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ml_nlp_get_info() -> dict:
    """Return ML-NLP integration info for discovery/registry."""
    return {
        "name": "ML-NLP",
        "repo": "https://github.com/NLP-LOVE/ML-NLP",
        "license": "unverified",
        "kind": "adapter",
        "available": _ML_NLP_AVAILABLE,
        "load_error": _ML_NLP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ml_nlp_available",
            "ml_nlp_memory_add",
            "ml_nlp_memory_search",
        ],
    }


__all__ = [
    "is_ml_nlp_available",
    "ml_nlp_memory_add",
    "ml_nlp_memory_search",
    "ml_nlp_get_info",
]

if _ML_NLP_AVAILABLE:
    _logger.info("ML-NLP adapter configured")
else:
    _logger.debug("ML-NLP adapter not configured")
