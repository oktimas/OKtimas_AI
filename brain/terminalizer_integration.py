"""terminalizer integration for OKTIMAS.

terminalizer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/faressoft/terminalizer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TERMINALIZER_URL',)
_TERMINALIZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TERMINALIZER_ENDPOINT = _val
        break
_TERMINALIZER_AVAILABLE = bool(_TERMINALIZER_ENDPOINT)
_TERMINALIZER_IMPORT_ERROR = None if _TERMINALIZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the terminalizer adapter"
)


_logger = logging.getLogger("oktimas.terminalizer")


def is_terminalizer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TERMINALIZER_AVAILABLE


def terminalizer_memory_add(text: str, namespace: str = "terminalizer") -> str:
    """Store a note in the OKTIMAS memory layer under the terminalizer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def terminalizer_memory_search(query: str, namespace: str = "terminalizer", k: int = 3) -> list:
    """Search OKTIMAS memory for terminalizer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def terminalizer_get_info() -> dict:
    """Return terminalizer integration info for discovery/registry."""
    return {
        "name": "terminalizer",
        "repo": "https://github.com/faressoft/terminalizer",
        "license": "unverified",
        "kind": "adapter",
        "available": _TERMINALIZER_AVAILABLE,
        "load_error": _TERMINALIZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_terminalizer_available",
            "terminalizer_memory_add",
            "terminalizer_memory_search",
        ],
    }


__all__ = [
    "is_terminalizer_available",
    "terminalizer_memory_add",
    "terminalizer_memory_search",
    "terminalizer_get_info",
]

if _TERMINALIZER_AVAILABLE:
    _logger.info("terminalizer adapter configured")
else:
    _logger.debug("terminalizer adapter not configured")
