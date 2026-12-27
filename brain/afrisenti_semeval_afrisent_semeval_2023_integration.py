"""afrisenti-semeval/afrisent-semeval-2023 integration for OKTIMAS.

afrisenti-semeval/afrisent-semeval-2023 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/afrisenti-semeval/afrisent-semeval-2023

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_URL',)
_AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_ENDPOINT = _val
        break
_AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_AVAILABLE = bool(_AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_ENDPOINT)
_AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_IMPORT_ERROR = None if _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the afrisenti-semeval/afrisent-semeval-2023 adapter"
)


_logger = logging.getLogger("oktimas.afrisenti_semeval_afrisent_semeval_2023")


def is_afrisenti_semeval_afrisent_semeval_2023_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_AVAILABLE


def afrisenti_semeval_afrisent_semeval_2023_memory_add(text: str, namespace: str = "afrisenti_semeval_afrisent_semeval_2023") -> str:
    """Store a note in the OKTIMAS memory layer under the afrisenti-semeval/afrisent-semeval-2023 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def afrisenti_semeval_afrisent_semeval_2023_memory_search(query: str, namespace: str = "afrisenti_semeval_afrisent_semeval_2023", k: int = 3) -> list:
    """Search OKTIMAS memory for afrisenti-semeval/afrisent-semeval-2023 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def afrisenti_semeval_afrisent_semeval_2023_get_info() -> dict:
    """Return afrisenti-semeval/afrisent-semeval-2023 integration info for discovery/registry."""
    return {
        "name": "afrisenti-semeval/afrisent-semeval-2023",
        "repo": "https://github.com/afrisenti-semeval/afrisent-semeval-2023",
        "license": "unverified",
        "kind": "adapter",
        "available": _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_AVAILABLE,
        "load_error": _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_afrisenti_semeval_afrisent_semeval_2023_available",
            "afrisenti_semeval_afrisent_semeval_2023_memory_add",
            "afrisenti_semeval_afrisent_semeval_2023_memory_search",
        ],
    }


__all__ = [
    "is_afrisenti_semeval_afrisent_semeval_2023_available",
    "afrisenti_semeval_afrisent_semeval_2023_memory_add",
    "afrisenti_semeval_afrisent_semeval_2023_memory_search",
    "afrisenti_semeval_afrisent_semeval_2023_get_info",
]

if _AFRISENTI_SEMEVAL_AFRISENT_SEMEVAL_2023_AVAILABLE:
    _logger.info("afrisenti-semeval/afrisent-semeval-2023 adapter configured")
else:
    _logger.debug("afrisenti-semeval/afrisent-semeval-2023 adapter not configured")
