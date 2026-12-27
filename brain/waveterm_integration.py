"""waveterm integration for OKTIMAS.

waveterm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wavetermdev/waveterm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WAVETERM_URL',)
_WAVETERM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WAVETERM_ENDPOINT = _val
        break
_WAVETERM_AVAILABLE = bool(_WAVETERM_ENDPOINT)
_WAVETERM_IMPORT_ERROR = None if _WAVETERM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the waveterm adapter"
)


_logger = logging.getLogger("oktimas.waveterm")


def is_waveterm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WAVETERM_AVAILABLE


def waveterm_memory_add(text: str, namespace: str = "waveterm") -> str:
    """Store a note in the OKTIMAS memory layer under the waveterm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def waveterm_memory_search(query: str, namespace: str = "waveterm", k: int = 3) -> list:
    """Search OKTIMAS memory for waveterm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def waveterm_get_info() -> dict:
    """Return waveterm integration info for discovery/registry."""
    return {
        "name": "waveterm",
        "repo": "https://github.com/wavetermdev/waveterm",
        "license": "unverified",
        "kind": "adapter",
        "available": _WAVETERM_AVAILABLE,
        "load_error": _WAVETERM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_waveterm_available",
            "waveterm_memory_add",
            "waveterm_memory_search",
        ],
    }


__all__ = [
    "is_waveterm_available",
    "waveterm_memory_add",
    "waveterm_memory_search",
    "waveterm_get_info",
]

if _WAVETERM_AVAILABLE:
    _logger.info("waveterm adapter configured")
else:
    _logger.debug("waveterm adapter not configured")
