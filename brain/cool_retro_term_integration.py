"""cool-retro-term integration for OKTIMAS.

cool-retro-term (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Swordfish90/cool-retro-term

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COOL_RETRO_TERM_URL',)
_COOL_RETRO_TERM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COOL_RETRO_TERM_ENDPOINT = _val
        break
_COOL_RETRO_TERM_AVAILABLE = bool(_COOL_RETRO_TERM_ENDPOINT)
_COOL_RETRO_TERM_IMPORT_ERROR = None if _COOL_RETRO_TERM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cool-retro-term adapter"
)


_logger = logging.getLogger("oktimas.cool_retro_term")


def is_cool_retro_term_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COOL_RETRO_TERM_AVAILABLE


def cool_retro_term_memory_add(text: str, namespace: str = "cool_retro_term") -> str:
    """Store a note in the OKTIMAS memory layer under the cool-retro-term namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cool_retro_term_memory_search(query: str, namespace: str = "cool_retro_term", k: int = 3) -> list:
    """Search OKTIMAS memory for cool-retro-term notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cool_retro_term_get_info() -> dict:
    """Return cool-retro-term integration info for discovery/registry."""
    return {
        "name": "cool-retro-term",
        "repo": "https://github.com/Swordfish90/cool-retro-term",
        "license": "unverified",
        "kind": "adapter",
        "available": _COOL_RETRO_TERM_AVAILABLE,
        "load_error": _COOL_RETRO_TERM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cool_retro_term_available",
            "cool_retro_term_memory_add",
            "cool_retro_term_memory_search",
        ],
    }


__all__ = [
    "is_cool_retro_term_available",
    "cool_retro_term_memory_add",
    "cool_retro_term_memory_search",
    "cool_retro_term_get_info",
]

if _COOL_RETRO_TERM_AVAILABLE:
    _logger.info("cool-retro-term adapter configured")
else:
    _logger.debug("cool-retro-term adapter not configured")
