"""Helsinki-NLP/Tatoeba-Challenge integration for OKTIMAS.

Helsinki-NLP/Tatoeba-Challenge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Helsinki-NLP/Tatoeba-Challenge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELSINKI_NLP_TATOEBA_CHALLENGE_URL',)
_HELSINKI_NLP_TATOEBA_CHALLENGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELSINKI_NLP_TATOEBA_CHALLENGE_ENDPOINT = _val
        break
_HELSINKI_NLP_TATOEBA_CHALLENGE_AVAILABLE = bool(_HELSINKI_NLP_TATOEBA_CHALLENGE_ENDPOINT)
_HELSINKI_NLP_TATOEBA_CHALLENGE_IMPORT_ERROR = None if _HELSINKI_NLP_TATOEBA_CHALLENGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Helsinki-NLP/Tatoeba-Challenge adapter"
)


_logger = logging.getLogger("oktimas.helsinki_nlp_tatoeba_challenge")


def is_helsinki_nlp_tatoeba_challenge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELSINKI_NLP_TATOEBA_CHALLENGE_AVAILABLE


def helsinki_nlp_tatoeba_challenge_memory_add(text: str, namespace: str = "helsinki_nlp_tatoeba_challenge") -> str:
    """Store a note in the OKTIMAS memory layer under the Helsinki-NLP/Tatoeba-Challenge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helsinki_nlp_tatoeba_challenge_memory_search(query: str, namespace: str = "helsinki_nlp_tatoeba_challenge", k: int = 3) -> list:
    """Search OKTIMAS memory for Helsinki-NLP/Tatoeba-Challenge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helsinki_nlp_tatoeba_challenge_get_info() -> dict:
    """Return Helsinki-NLP/Tatoeba-Challenge integration info for discovery/registry."""
    return {
        "name": "Helsinki-NLP/Tatoeba-Challenge",
        "repo": "https://github.com/Helsinki-NLP/Tatoeba-Challenge",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELSINKI_NLP_TATOEBA_CHALLENGE_AVAILABLE,
        "load_error": _HELSINKI_NLP_TATOEBA_CHALLENGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helsinki_nlp_tatoeba_challenge_available",
            "helsinki_nlp_tatoeba_challenge_memory_add",
            "helsinki_nlp_tatoeba_challenge_memory_search",
        ],
    }


__all__ = [
    "is_helsinki_nlp_tatoeba_challenge_available",
    "helsinki_nlp_tatoeba_challenge_memory_add",
    "helsinki_nlp_tatoeba_challenge_memory_search",
    "helsinki_nlp_tatoeba_challenge_get_info",
]

if _HELSINKI_NLP_TATOEBA_CHALLENGE_AVAILABLE:
    _logger.info("Helsinki-NLP/Tatoeba-Challenge adapter configured")
else:
    _logger.debug("Helsinki-NLP/Tatoeba-Challenge adapter not configured")
