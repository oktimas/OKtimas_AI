"""diaspora/diaspora integration for OKTIMAS.

diaspora/diaspora (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/diaspora/diaspora

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIASPORA_DIASPORA_URL',)
_DIASPORA_DIASPORA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIASPORA_DIASPORA_ENDPOINT = _val
        break
_DIASPORA_DIASPORA_AVAILABLE = bool(_DIASPORA_DIASPORA_ENDPOINT)
_DIASPORA_DIASPORA_IMPORT_ERROR = None if _DIASPORA_DIASPORA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the diaspora/diaspora adapter"
)


_logger = logging.getLogger("oktimas.diaspora_diaspora")


def is_diaspora_diaspora_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIASPORA_DIASPORA_AVAILABLE


def diaspora_diaspora_memory_add(text: str, namespace: str = "diaspora_diaspora") -> str:
    """Store a note in the OKTIMAS memory layer under the diaspora/diaspora namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def diaspora_diaspora_memory_search(query: str, namespace: str = "diaspora_diaspora", k: int = 3) -> list:
    """Search OKTIMAS memory for diaspora/diaspora notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def diaspora_diaspora_get_info() -> dict:
    """Return diaspora/diaspora integration info for discovery/registry."""
    return {
        "name": "diaspora/diaspora",
        "repo": "https://github.com/diaspora/diaspora",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIASPORA_DIASPORA_AVAILABLE,
        "load_error": _DIASPORA_DIASPORA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_diaspora_diaspora_available",
            "diaspora_diaspora_memory_add",
            "diaspora_diaspora_memory_search",
        ],
    }


__all__ = [
    "is_diaspora_diaspora_available",
    "diaspora_diaspora_memory_add",
    "diaspora_diaspora_memory_search",
    "diaspora_diaspora_get_info",
]

if _DIASPORA_DIASPORA_AVAILABLE:
    _logger.info("diaspora/diaspora adapter configured")
else:
    _logger.debug("diaspora/diaspora adapter not configured")
