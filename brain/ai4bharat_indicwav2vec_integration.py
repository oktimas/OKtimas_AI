"""AI4Bharat/IndicWav2Vec integration for OKTIMAS.

AI4Bharat/IndicWav2Vec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AI4Bharat/IndicWav2Vec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI4BHARAT_INDICWAV2VEC_URL',)
_AI4BHARAT_INDICWAV2VEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI4BHARAT_INDICWAV2VEC_ENDPOINT = _val
        break
_AI4BHARAT_INDICWAV2VEC_AVAILABLE = bool(_AI4BHARAT_INDICWAV2VEC_ENDPOINT)
_AI4BHARAT_INDICWAV2VEC_IMPORT_ERROR = None if _AI4BHARAT_INDICWAV2VEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI4Bharat/IndicWav2Vec adapter"
)


_logger = logging.getLogger("oktimas.ai4bharat_indicwav2vec")


def is_ai4bharat_indicwav2vec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI4BHARAT_INDICWAV2VEC_AVAILABLE


def ai4bharat_indicwav2vec_memory_add(text: str, namespace: str = "ai4bharat_indicwav2vec") -> str:
    """Store a note in the OKTIMAS memory layer under the AI4Bharat/IndicWav2Vec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai4bharat_indicwav2vec_memory_search(query: str, namespace: str = "ai4bharat_indicwav2vec", k: int = 3) -> list:
    """Search OKTIMAS memory for AI4Bharat/IndicWav2Vec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai4bharat_indicwav2vec_get_info() -> dict:
    """Return AI4Bharat/IndicWav2Vec integration info for discovery/registry."""
    return {
        "name": "AI4Bharat/IndicWav2Vec",
        "repo": "https://github.com/AI4Bharat/IndicWav2Vec",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI4BHARAT_INDICWAV2VEC_AVAILABLE,
        "load_error": _AI4BHARAT_INDICWAV2VEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai4bharat_indicwav2vec_available",
            "ai4bharat_indicwav2vec_memory_add",
            "ai4bharat_indicwav2vec_memory_search",
        ],
    }


__all__ = [
    "is_ai4bharat_indicwav2vec_available",
    "ai4bharat_indicwav2vec_memory_add",
    "ai4bharat_indicwav2vec_memory_search",
    "ai4bharat_indicwav2vec_get_info",
]

if _AI4BHARAT_INDICWAV2VEC_AVAILABLE:
    _logger.info("AI4Bharat/IndicWav2Vec adapter configured")
else:
    _logger.debug("AI4Bharat/IndicWav2Vec adapter not configured")
