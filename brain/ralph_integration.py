"""ralph integration for OKTIMAS.

ralph (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snarktank/ralph

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RALPH_URL',)
_RALPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RALPH_ENDPOINT = _val
        break
_RALPH_AVAILABLE = bool(_RALPH_ENDPOINT)
_RALPH_IMPORT_ERROR = None if _RALPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ralph adapter"
)


_logger = logging.getLogger("oktimas.ralph")


def is_ralph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RALPH_AVAILABLE


def ralph_memory_add(text: str, namespace: str = "ralph") -> str:
    """Store a note in the OKTIMAS memory layer under the ralph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ralph_memory_search(query: str, namespace: str = "ralph", k: int = 3) -> list:
    """Search OKTIMAS memory for ralph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ralph_get_info() -> dict:
    """Return ralph integration info for discovery/registry."""
    return {
        "name": "ralph",
        "repo": "https://github.com/snarktank/ralph",
        "license": "unverified",
        "kind": "adapter",
        "available": _RALPH_AVAILABLE,
        "load_error": _RALPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ralph_available",
            "ralph_memory_add",
            "ralph_memory_search",
        ],
    }


__all__ = [
    "is_ralph_available",
    "ralph_memory_add",
    "ralph_memory_search",
    "ralph_get_info",
]

if _RALPH_AVAILABLE:
    _logger.info("ralph adapter configured")
else:
    _logger.debug("ralph adapter not configured")
