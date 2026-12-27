"""failproofai integration for OKTIMAS.

failproofai (NOASSERTION) [37] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FailproofAI/failproofai

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FAILPROOFAI_URL',)
_FAILPROOFAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FAILPROOFAI_ENDPOINT = _val
        break
_FAILPROOFAI_AVAILABLE = bool(_FAILPROOFAI_ENDPOINT)
_FAILPROOFAI_IMPORT_ERROR = None if _FAILPROOFAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the failproofai adapter"
)


_logger = logging.getLogger("oktimas.failproofai")


def is_failproofai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FAILPROOFAI_AVAILABLE


def failproofai_memory_add(text: str, namespace: str = "failproofai") -> str:
    """Store a note in the OKTIMAS memory layer under the failproofai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def failproofai_memory_search(query: str, namespace: str = "failproofai", k: int = 3) -> list:
    """Search OKTIMAS memory for failproofai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def failproofai_get_info() -> dict:
    """Return failproofai integration info for discovery/registry."""
    return {
        "name": "failproofai",
        "repo": "https://github.com/FailproofAI/failproofai",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _FAILPROOFAI_AVAILABLE,
        "load_error": _FAILPROOFAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_failproofai_available",
            "failproofai_memory_add",
            "failproofai_memory_search",
        ],
    }


__all__ = [
    "is_failproofai_available",
    "failproofai_memory_add",
    "failproofai_memory_search",
    "failproofai_get_info",
]

if _FAILPROOFAI_AVAILABLE:
    _logger.info("failproofai adapter configured")
else:
    _logger.debug("failproofai adapter not configured")
