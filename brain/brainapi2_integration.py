"""BrainAPI2 integration for OKTIMAS.

BrainAPI2 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Lumen-Labs/brainapi2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRAINAPI2_URL',)
_BRAINAPI2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRAINAPI2_ENDPOINT = _val
        break
_BRAINAPI2_AVAILABLE = bool(_BRAINAPI2_ENDPOINT)
_BRAINAPI2_IMPORT_ERROR = None if _BRAINAPI2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BrainAPI2 adapter"
)


_logger = logging.getLogger("oktimas.brainapi2")


def is_brainapi2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRAINAPI2_AVAILABLE


def brainapi2_memory_add(text: str, namespace: str = "brainapi2") -> str:
    """Store a note in the OKTIMAS memory layer under the BrainAPI2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brainapi2_memory_search(query: str, namespace: str = "brainapi2", k: int = 3) -> list:
    """Search OKTIMAS memory for BrainAPI2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brainapi2_get_info() -> dict:
    """Return BrainAPI2 integration info for discovery/registry."""
    return {
        "name": "BrainAPI2",
        "repo": "https://github.com/Lumen-Labs/brainapi2",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRAINAPI2_AVAILABLE,
        "load_error": _BRAINAPI2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brainapi2_available",
            "brainapi2_memory_add",
            "brainapi2_memory_search",
        ],
    }


__all__ = [
    "is_brainapi2_available",
    "brainapi2_memory_add",
    "brainapi2_memory_search",
    "brainapi2_get_info",
]

if _BRAINAPI2_AVAILABLE:
    _logger.info("BrainAPI2 adapter configured")
else:
    _logger.debug("BrainAPI2 adapter not configured")
