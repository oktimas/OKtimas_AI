"""exo integration for OKTIMAS.

exo (unverified) [398] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/exo-explore/exo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXO_URL',)
_EXO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXO_ENDPOINT = _val
        break
_EXO_AVAILABLE = bool(_EXO_ENDPOINT)
_EXO_IMPORT_ERROR = None if _EXO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the exo adapter"
)


_logger = logging.getLogger("oktimas.exo")


def is_exo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXO_AVAILABLE


def exo_memory_add(text: str, namespace: str = "exo") -> str:
    """Store a note in the OKTIMAS memory layer under the exo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exo_memory_search(query: str, namespace: str = "exo", k: int = 3) -> list:
    """Search OKTIMAS memory for exo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exo_get_info() -> dict:
    """Return exo integration info for discovery/registry."""
    return {
        "name": "exo",
        "repo": "https://github.com/exo-explore/exo",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXO_AVAILABLE,
        "load_error": _EXO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exo_available",
            "exo_memory_add",
            "exo_memory_search",
        ],
    }


__all__ = [
    "is_exo_available",
    "exo_memory_add",
    "exo_memory_search",
    "exo_get_info",
]

if _EXO_AVAILABLE:
    _logger.info("exo adapter configured")
else:
    _logger.debug("exo adapter not configured")
