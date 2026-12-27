"""gensim integration for OKTIMAS.

gensim (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/piskvorky/gensim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENSIM_URL',)
_GENSIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENSIM_ENDPOINT = _val
        break
_GENSIM_AVAILABLE = bool(_GENSIM_ENDPOINT)
_GENSIM_IMPORT_ERROR = None if _GENSIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gensim adapter"
)


_logger = logging.getLogger("oktimas.gensim")


def is_gensim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENSIM_AVAILABLE


def gensim_memory_add(text: str, namespace: str = "gensim") -> str:
    """Store a note in the OKTIMAS memory layer under the gensim namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gensim_memory_search(query: str, namespace: str = "gensim", k: int = 3) -> list:
    """Search OKTIMAS memory for gensim notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gensim_get_info() -> dict:
    """Return gensim integration info for discovery/registry."""
    return {
        "name": "gensim",
        "repo": "https://github.com/piskvorky/gensim",
        "license": "unverified",
        "kind": "adapter",
        "available": _GENSIM_AVAILABLE,
        "load_error": _GENSIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gensim_available",
            "gensim_memory_add",
            "gensim_memory_search",
        ],
    }


__all__ = [
    "is_gensim_available",
    "gensim_memory_add",
    "gensim_memory_search",
    "gensim_get_info",
]

if _GENSIM_AVAILABLE:
    _logger.info("gensim adapter configured")
else:
    _logger.debug("gensim adapter not configured")
