"""CodexPlusPlus integration for OKTIMAS.

CodexPlusPlus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BigPizzaV3/CodexPlusPlus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEXPLUSPLUS_URL',)
_CODEXPLUSPLUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEXPLUSPLUS_ENDPOINT = _val
        break
_CODEXPLUSPLUS_AVAILABLE = bool(_CODEXPLUSPLUS_ENDPOINT)
_CODEXPLUSPLUS_IMPORT_ERROR = None if _CODEXPLUSPLUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CodexPlusPlus adapter"
)


_logger = logging.getLogger("oktimas.codexplusplus")


def is_codexplusplus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEXPLUSPLUS_AVAILABLE


def codexplusplus_memory_add(text: str, namespace: str = "codexplusplus") -> str:
    """Store a note in the OKTIMAS memory layer under the CodexPlusPlus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codexplusplus_memory_search(query: str, namespace: str = "codexplusplus", k: int = 3) -> list:
    """Search OKTIMAS memory for CodexPlusPlus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codexplusplus_get_info() -> dict:
    """Return CodexPlusPlus integration info for discovery/registry."""
    return {
        "name": "CodexPlusPlus",
        "repo": "https://github.com/BigPizzaV3/CodexPlusPlus",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEXPLUSPLUS_AVAILABLE,
        "load_error": _CODEXPLUSPLUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codexplusplus_available",
            "codexplusplus_memory_add",
            "codexplusplus_memory_search",
        ],
    }


__all__ = [
    "is_codexplusplus_available",
    "codexplusplus_memory_add",
    "codexplusplus_memory_search",
    "codexplusplus_get_info",
]

if _CODEXPLUSPLUS_AVAILABLE:
    _logger.info("CodexPlusPlus adapter configured")
else:
    _logger.debug("CodexPlusPlus adapter not configured")
