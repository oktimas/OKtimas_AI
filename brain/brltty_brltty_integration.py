"""brltty/brltty integration for OKTIMAS.

brltty/brltty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/brltty/brltty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BRLTTY_BRLTTY_URL',)
_BRLTTY_BRLTTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRLTTY_BRLTTY_ENDPOINT = _val
        break
_BRLTTY_BRLTTY_AVAILABLE = bool(_BRLTTY_BRLTTY_ENDPOINT)
_BRLTTY_BRLTTY_IMPORT_ERROR = None if _BRLTTY_BRLTTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the brltty/brltty adapter"
)


_logger = logging.getLogger("oktimas.brltty_brltty")


def is_brltty_brltty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRLTTY_BRLTTY_AVAILABLE


def brltty_brltty_memory_add(text: str, namespace: str = "brltty_brltty") -> str:
    """Store a note in the OKTIMAS memory layer under the brltty/brltty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def brltty_brltty_memory_search(query: str, namespace: str = "brltty_brltty", k: int = 3) -> list:
    """Search OKTIMAS memory for brltty/brltty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def brltty_brltty_get_info() -> dict:
    """Return brltty/brltty integration info for discovery/registry."""
    return {
        "name": "brltty/brltty",
        "repo": "https://github.com/brltty/brltty",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRLTTY_BRLTTY_AVAILABLE,
        "load_error": _BRLTTY_BRLTTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_brltty_brltty_available",
            "brltty_brltty_memory_add",
            "brltty_brltty_memory_search",
        ],
    }


__all__ = [
    "is_brltty_brltty_available",
    "brltty_brltty_memory_add",
    "brltty_brltty_memory_search",
    "brltty_brltty_get_info",
]

if _BRLTTY_BRLTTY_AVAILABLE:
    _logger.info("brltty/brltty adapter configured")
else:
    _logger.debug("brltty/brltty adapter not configured")
