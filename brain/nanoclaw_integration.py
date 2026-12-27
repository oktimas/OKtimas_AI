"""nanoclaw integration for OKTIMAS.

nanoclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nanocoai/nanoclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANOCLAW_URL',)
_NANOCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANOCLAW_ENDPOINT = _val
        break
_NANOCLAW_AVAILABLE = bool(_NANOCLAW_ENDPOINT)
_NANOCLAW_IMPORT_ERROR = None if _NANOCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanoclaw adapter"
)


_logger = logging.getLogger("oktimas.nanoclaw")


def is_nanoclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANOCLAW_AVAILABLE


def nanoclaw_memory_add(text: str, namespace: str = "nanoclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the nanoclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nanoclaw_memory_search(query: str, namespace: str = "nanoclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for nanoclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nanoclaw_get_info() -> dict:
    """Return nanoclaw integration info for discovery/registry."""
    return {
        "name": "nanoclaw",
        "repo": "https://github.com/nanocoai/nanoclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _NANOCLAW_AVAILABLE,
        "load_error": _NANOCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nanoclaw_available",
            "nanoclaw_memory_add",
            "nanoclaw_memory_search",
        ],
    }


__all__ = [
    "is_nanoclaw_available",
    "nanoclaw_memory_add",
    "nanoclaw_memory_search",
    "nanoclaw_get_info",
]

if _NANOCLAW_AVAILABLE:
    _logger.info("nanoclaw adapter configured")
else:
    _logger.debug("nanoclaw adapter not configured")
