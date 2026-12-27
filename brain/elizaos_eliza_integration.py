"""eliza integration for OKTIMAS.

eliza (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elizaos/eliza

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELIZAOS_ELIZA_URL',)
_ELIZAOS_ELIZA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELIZAOS_ELIZA_ENDPOINT = _val
        break
_ELIZAOS_ELIZA_AVAILABLE = bool(_ELIZAOS_ELIZA_ENDPOINT)
_ELIZAOS_ELIZA_IMPORT_ERROR = None if _ELIZAOS_ELIZA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eliza adapter"
)


_logger = logging.getLogger("oktimas.elizaos_eliza")


def is_elizaos_eliza_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELIZAOS_ELIZA_AVAILABLE


def elizaos_eliza_memory_add(text: str, namespace: str = "elizaos_eliza") -> str:
    """Store a note in the OKTIMAS memory layer under the eliza namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elizaos_eliza_memory_search(query: str, namespace: str = "elizaos_eliza", k: int = 3) -> list:
    """Search OKTIMAS memory for eliza notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elizaos_eliza_get_info() -> dict:
    """Return eliza integration info for discovery/registry."""
    return {
        "name": "eliza",
        "repo": "https://github.com/elizaos/eliza",
        "license": "MIT",
        "kind": "adapter",
        "available": _ELIZAOS_ELIZA_AVAILABLE,
        "load_error": _ELIZAOS_ELIZA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elizaos_eliza_available",
            "elizaos_eliza_memory_add",
            "elizaos_eliza_memory_search",
        ],
    }


__all__ = [
    "is_elizaos_eliza_available",
    "elizaos_eliza_memory_add",
    "elizaos_eliza_memory_search",
    "elizaos_eliza_get_info",
]

if _ELIZAOS_ELIZA_AVAILABLE:
    _logger.info("eliza adapter configured")
else:
    _logger.debug("eliza adapter not configured")
