"""PaddleNLP integration for OKTIMAS.

PaddleNLP (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paddlepaddle/paddlenlp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PADDLENLP_URL',)
_PADDLENLP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PADDLENLP_ENDPOINT = _val
        break
_PADDLENLP_AVAILABLE = bool(_PADDLENLP_ENDPOINT)
_PADDLENLP_IMPORT_ERROR = None if _PADDLENLP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PaddleNLP adapter"
)


_logger = logging.getLogger("oktimas.paddlenlp")


def is_paddlenlp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PADDLENLP_AVAILABLE


def paddlenlp_memory_add(text: str, namespace: str = "paddlenlp") -> str:
    """Store a note in the OKTIMAS memory layer under the PaddleNLP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paddlenlp_memory_search(query: str, namespace: str = "paddlenlp", k: int = 3) -> list:
    """Search OKTIMAS memory for PaddleNLP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paddlenlp_get_info() -> dict:
    """Return PaddleNLP integration info for discovery/registry."""
    return {
        "name": "PaddleNLP",
        "repo": "https://github.com/paddlepaddle/paddlenlp",
        "license": "unverified",
        "kind": "adapter",
        "available": _PADDLENLP_AVAILABLE,
        "load_error": _PADDLENLP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paddlenlp_available",
            "paddlenlp_memory_add",
            "paddlenlp_memory_search",
        ],
    }


__all__ = [
    "is_paddlenlp_available",
    "paddlenlp_memory_add",
    "paddlenlp_memory_search",
    "paddlenlp_get_info",
]

if _PADDLENLP_AVAILABLE:
    _logger.info("PaddleNLP adapter configured")
else:
    _logger.debug("PaddleNLP adapter not configured")
