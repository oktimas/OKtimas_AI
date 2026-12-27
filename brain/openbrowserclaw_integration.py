"""openbrowserclaw integration for OKTIMAS.

openbrowserclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wexare-ai/openbrowserclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBROWSERCLAW_URL',)
_OPENBROWSERCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBROWSERCLAW_ENDPOINT = _val
        break
_OPENBROWSERCLAW_AVAILABLE = bool(_OPENBROWSERCLAW_ENDPOINT)
_OPENBROWSERCLAW_IMPORT_ERROR = None if _OPENBROWSERCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openbrowserclaw adapter"
)


_logger = logging.getLogger("oktimas.openbrowserclaw")


def is_openbrowserclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBROWSERCLAW_AVAILABLE


def openbrowserclaw_memory_add(text: str, namespace: str = "openbrowserclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the openbrowserclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbrowserclaw_memory_search(query: str, namespace: str = "openbrowserclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for openbrowserclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbrowserclaw_get_info() -> dict:
    """Return openbrowserclaw integration info for discovery/registry."""
    return {
        "name": "openbrowserclaw",
        "repo": "https://github.com/wexare-ai/openbrowserclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBROWSERCLAW_AVAILABLE,
        "load_error": _OPENBROWSERCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbrowserclaw_available",
            "openbrowserclaw_memory_add",
            "openbrowserclaw_memory_search",
        ],
    }


__all__ = [
    "is_openbrowserclaw_available",
    "openbrowserclaw_memory_add",
    "openbrowserclaw_memory_search",
    "openbrowserclaw_get_info",
]

if _OPENBROWSERCLAW_AVAILABLE:
    _logger.info("openbrowserclaw adapter configured")
else:
    _logger.debug("openbrowserclaw adapter not configured")
