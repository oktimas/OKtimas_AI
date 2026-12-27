"""oetiker/SmokePing integration for OKTIMAS.

oetiker/SmokePing (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oetiker/SmokePing

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OETIKER_SMOKEPING_URL',)
_OETIKER_SMOKEPING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OETIKER_SMOKEPING_ENDPOINT = _val
        break
_OETIKER_SMOKEPING_AVAILABLE = bool(_OETIKER_SMOKEPING_ENDPOINT)
_OETIKER_SMOKEPING_IMPORT_ERROR = None if _OETIKER_SMOKEPING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oetiker/SmokePing adapter"
)


_logger = logging.getLogger("oktimas.oetiker_smokeping")


def is_oetiker_smokeping_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OETIKER_SMOKEPING_AVAILABLE


def oetiker_smokeping_memory_add(text: str, namespace: str = "oetiker_smokeping") -> str:
    """Store a note in the OKTIMAS memory layer under the oetiker/SmokePing namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oetiker_smokeping_memory_search(query: str, namespace: str = "oetiker_smokeping", k: int = 3) -> list:
    """Search OKTIMAS memory for oetiker/SmokePing notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oetiker_smokeping_get_info() -> dict:
    """Return oetiker/SmokePing integration info for discovery/registry."""
    return {
        "name": "oetiker/SmokePing",
        "repo": "https://github.com/oetiker/SmokePing",
        "license": "unverified",
        "kind": "adapter",
        "available": _OETIKER_SMOKEPING_AVAILABLE,
        "load_error": _OETIKER_SMOKEPING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oetiker_smokeping_available",
            "oetiker_smokeping_memory_add",
            "oetiker_smokeping_memory_search",
        ],
    }


__all__ = [
    "is_oetiker_smokeping_available",
    "oetiker_smokeping_memory_add",
    "oetiker_smokeping_memory_search",
    "oetiker_smokeping_get_info",
]

if _OETIKER_SMOKEPING_AVAILABLE:
    _logger.info("oetiker/SmokePing adapter configured")
else:
    _logger.debug("oetiker/SmokePing adapter not configured")
