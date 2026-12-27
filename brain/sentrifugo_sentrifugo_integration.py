"""sentrifugo/Sentrifugo integration for OKTIMAS.

sentrifugo/Sentrifugo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sentrifugo/Sentrifugo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SENTRIFUGO_SENTRIFUGO_URL',)
_SENTRIFUGO_SENTRIFUGO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SENTRIFUGO_SENTRIFUGO_ENDPOINT = _val
        break
_SENTRIFUGO_SENTRIFUGO_AVAILABLE = bool(_SENTRIFUGO_SENTRIFUGO_ENDPOINT)
_SENTRIFUGO_SENTRIFUGO_IMPORT_ERROR = None if _SENTRIFUGO_SENTRIFUGO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sentrifugo/Sentrifugo adapter"
)


_logger = logging.getLogger("oktimas.sentrifugo_sentrifugo")


def is_sentrifugo_sentrifugo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SENTRIFUGO_SENTRIFUGO_AVAILABLE


def sentrifugo_sentrifugo_memory_add(text: str, namespace: str = "sentrifugo_sentrifugo") -> str:
    """Store a note in the OKTIMAS memory layer under the sentrifugo/Sentrifugo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sentrifugo_sentrifugo_memory_search(query: str, namespace: str = "sentrifugo_sentrifugo", k: int = 3) -> list:
    """Search OKTIMAS memory for sentrifugo/Sentrifugo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sentrifugo_sentrifugo_get_info() -> dict:
    """Return sentrifugo/Sentrifugo integration info for discovery/registry."""
    return {
        "name": "sentrifugo/Sentrifugo",
        "repo": "https://github.com/sentrifugo/Sentrifugo",
        "license": "unverified",
        "kind": "adapter",
        "available": _SENTRIFUGO_SENTRIFUGO_AVAILABLE,
        "load_error": _SENTRIFUGO_SENTRIFUGO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sentrifugo_sentrifugo_available",
            "sentrifugo_sentrifugo_memory_add",
            "sentrifugo_sentrifugo_memory_search",
        ],
    }


__all__ = [
    "is_sentrifugo_sentrifugo_available",
    "sentrifugo_sentrifugo_memory_add",
    "sentrifugo_sentrifugo_memory_search",
    "sentrifugo_sentrifugo_get_info",
]

if _SENTRIFUGO_SENTRIFUGO_AVAILABLE:
    _logger.info("sentrifugo/Sentrifugo adapter configured")
else:
    _logger.debug("sentrifugo/Sentrifugo adapter not configured")
