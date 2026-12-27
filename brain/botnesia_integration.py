"""BotNesia integration for OKTIMAS.

BotNesia (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/botnesia/botnesia-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOTNESIA_URL',)
_BOTNESIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOTNESIA_ENDPOINT = _val
        break
_BOTNESIA_AVAILABLE = bool(_BOTNESIA_ENDPOINT)
_BOTNESIA_IMPORT_ERROR = None if _BOTNESIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BotNesia adapter"
)


_logger = logging.getLogger("oktimas.botnesia")


def is_botnesia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOTNESIA_AVAILABLE


def botnesia_memory_add(text: str, namespace: str = "botnesia") -> str:
    """Store a note in the OKTIMAS memory layer under the BotNesia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def botnesia_memory_search(query: str, namespace: str = "botnesia", k: int = 3) -> list:
    """Search OKTIMAS memory for BotNesia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def botnesia_get_info() -> dict:
    """Return BotNesia integration info for discovery/registry."""
    return {
        "name": "BotNesia",
        "repo": "https://github.com/botnesia/botnesia-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOTNESIA_AVAILABLE,
        "load_error": _BOTNESIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_botnesia_available",
            "botnesia_memory_add",
            "botnesia_memory_search",
        ],
    }


__all__ = [
    "is_botnesia_available",
    "botnesia_memory_add",
    "botnesia_memory_search",
    "botnesia_get_info",
]

if _BOTNESIA_AVAILABLE:
    _logger.info("BotNesia adapter configured")
else:
    _logger.debug("BotNesia adapter not configured")
