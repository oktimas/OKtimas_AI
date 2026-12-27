"""moltworker integration for OKTIMAS.

moltworker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/moltworker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLTWORKER_URL',)
_MOLTWORKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLTWORKER_ENDPOINT = _val
        break
_MOLTWORKER_AVAILABLE = bool(_MOLTWORKER_ENDPOINT)
_MOLTWORKER_IMPORT_ERROR = None if _MOLTWORKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the moltworker adapter"
)


_logger = logging.getLogger("oktimas.moltworker")


def is_moltworker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLTWORKER_AVAILABLE


def moltworker_memory_add(text: str, namespace: str = "moltworker") -> str:
    """Store a note in the OKTIMAS memory layer under the moltworker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moltworker_memory_search(query: str, namespace: str = "moltworker", k: int = 3) -> list:
    """Search OKTIMAS memory for moltworker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moltworker_get_info() -> dict:
    """Return moltworker integration info for discovery/registry."""
    return {
        "name": "moltworker",
        "repo": "https://github.com/cloudflare/moltworker",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLTWORKER_AVAILABLE,
        "load_error": _MOLTWORKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moltworker_available",
            "moltworker_memory_add",
            "moltworker_memory_search",
        ],
    }


__all__ = [
    "is_moltworker_available",
    "moltworker_memory_add",
    "moltworker_memory_search",
    "moltworker_get_info",
]

if _MOLTWORKER_AVAILABLE:
    _logger.info("moltworker adapter configured")
else:
    _logger.debug("moltworker adapter not configured")
