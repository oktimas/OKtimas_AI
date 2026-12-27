"""d2l-en integration for OKTIMAS.

d2l-en (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/d2l-ai/d2l-en

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('D2L_EN_URL',)
_D2L_EN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _D2L_EN_ENDPOINT = _val
        break
_D2L_EN_AVAILABLE = bool(_D2L_EN_ENDPOINT)
_D2L_EN_IMPORT_ERROR = None if _D2L_EN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the d2l-en adapter"
)


_logger = logging.getLogger("oktimas.d2l_en")


def is_d2l_en_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _D2L_EN_AVAILABLE


def d2l_en_memory_add(text: str, namespace: str = "d2l_en") -> str:
    """Store a note in the OKTIMAS memory layer under the d2l-en namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def d2l_en_memory_search(query: str, namespace: str = "d2l_en", k: int = 3) -> list:
    """Search OKTIMAS memory for d2l-en notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def d2l_en_get_info() -> dict:
    """Return d2l-en integration info for discovery/registry."""
    return {
        "name": "d2l-en",
        "repo": "https://github.com/d2l-ai/d2l-en",
        "license": "unverified",
        "kind": "adapter",
        "available": _D2L_EN_AVAILABLE,
        "load_error": _D2L_EN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_d2l_en_available",
            "d2l_en_memory_add",
            "d2l_en_memory_search",
        ],
    }


__all__ = [
    "is_d2l_en_available",
    "d2l_en_memory_add",
    "d2l_en_memory_search",
    "d2l_en_get_info",
]

if _D2L_EN_AVAILABLE:
    _logger.info("d2l-en adapter configured")
else:
    _logger.debug("d2l-en adapter not configured")
