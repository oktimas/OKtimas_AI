"""Helsinki-NLP/OpusFilter integration for OKTIMAS.

Helsinki-NLP/OpusFilter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Helsinki-NLP/OpusFilter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELSINKI_NLP_OPUSFILTER_URL',)
_HELSINKI_NLP_OPUSFILTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELSINKI_NLP_OPUSFILTER_ENDPOINT = _val
        break
_HELSINKI_NLP_OPUSFILTER_AVAILABLE = bool(_HELSINKI_NLP_OPUSFILTER_ENDPOINT)
_HELSINKI_NLP_OPUSFILTER_IMPORT_ERROR = None if _HELSINKI_NLP_OPUSFILTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Helsinki-NLP/OpusFilter adapter"
)


_logger = logging.getLogger("oktimas.helsinki_nlp_opusfilter")


def is_helsinki_nlp_opusfilter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELSINKI_NLP_OPUSFILTER_AVAILABLE


def helsinki_nlp_opusfilter_memory_add(text: str, namespace: str = "helsinki_nlp_opusfilter") -> str:
    """Store a note in the OKTIMAS memory layer under the Helsinki-NLP/OpusFilter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def helsinki_nlp_opusfilter_memory_search(query: str, namespace: str = "helsinki_nlp_opusfilter", k: int = 3) -> list:
    """Search OKTIMAS memory for Helsinki-NLP/OpusFilter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def helsinki_nlp_opusfilter_get_info() -> dict:
    """Return Helsinki-NLP/OpusFilter integration info for discovery/registry."""
    return {
        "name": "Helsinki-NLP/OpusFilter",
        "repo": "https://github.com/Helsinki-NLP/OpusFilter",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELSINKI_NLP_OPUSFILTER_AVAILABLE,
        "load_error": _HELSINKI_NLP_OPUSFILTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_helsinki_nlp_opusfilter_available",
            "helsinki_nlp_opusfilter_memory_add",
            "helsinki_nlp_opusfilter_memory_search",
        ],
    }


__all__ = [
    "is_helsinki_nlp_opusfilter_available",
    "helsinki_nlp_opusfilter_memory_add",
    "helsinki_nlp_opusfilter_memory_search",
    "helsinki_nlp_opusfilter_get_info",
]

if _HELSINKI_NLP_OPUSFILTER_AVAILABLE:
    _logger.info("Helsinki-NLP/OpusFilter adapter configured")
else:
    _logger.debug("Helsinki-NLP/OpusFilter adapter not configured")
