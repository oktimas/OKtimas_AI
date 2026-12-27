"""dramaclaw integration for OKTIMAS.

dramaclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dramaclaw/dramaclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DRAMACLAW_URL',)
_DRAMACLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DRAMACLAW_ENDPOINT = _val
        break
_DRAMACLAW_AVAILABLE = bool(_DRAMACLAW_ENDPOINT)
_DRAMACLAW_IMPORT_ERROR = None if _DRAMACLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dramaclaw adapter"
)


_logger = logging.getLogger("oktimas.dramaclaw")


def is_dramaclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DRAMACLAW_AVAILABLE


def dramaclaw_memory_add(text: str, namespace: str = "dramaclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the dramaclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dramaclaw_memory_search(query: str, namespace: str = "dramaclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for dramaclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dramaclaw_get_info() -> dict:
    """Return dramaclaw integration info for discovery/registry."""
    return {
        "name": "dramaclaw",
        "repo": "https://github.com/dramaclaw/dramaclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _DRAMACLAW_AVAILABLE,
        "load_error": _DRAMACLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dramaclaw_available",
            "dramaclaw_memory_add",
            "dramaclaw_memory_search",
        ],
    }


__all__ = [
    "is_dramaclaw_available",
    "dramaclaw_memory_add",
    "dramaclaw_memory_search",
    "dramaclaw_get_info",
]

if _DRAMACLAW_AVAILABLE:
    _logger.info("dramaclaw adapter configured")
else:
    _logger.debug("dramaclaw adapter not configured")
