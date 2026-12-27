"""nautobot/nautobot integration for OKTIMAS.

nautobot/nautobot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nautobot/nautobot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAUTOBOT_NAUTOBOT_URL',)
_NAUTOBOT_NAUTOBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAUTOBOT_NAUTOBOT_ENDPOINT = _val
        break
_NAUTOBOT_NAUTOBOT_AVAILABLE = bool(_NAUTOBOT_NAUTOBOT_ENDPOINT)
_NAUTOBOT_NAUTOBOT_IMPORT_ERROR = None if _NAUTOBOT_NAUTOBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nautobot/nautobot adapter"
)


_logger = logging.getLogger("oktimas.nautobot_nautobot")


def is_nautobot_nautobot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAUTOBOT_NAUTOBOT_AVAILABLE


def nautobot_nautobot_memory_add(text: str, namespace: str = "nautobot_nautobot") -> str:
    """Store a note in the OKTIMAS memory layer under the nautobot/nautobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nautobot_nautobot_memory_search(query: str, namespace: str = "nautobot_nautobot", k: int = 3) -> list:
    """Search OKTIMAS memory for nautobot/nautobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nautobot_nautobot_get_info() -> dict:
    """Return nautobot/nautobot integration info for discovery/registry."""
    return {
        "name": "nautobot/nautobot",
        "repo": "https://github.com/nautobot/nautobot",
        "license": "unverified",
        "kind": "adapter",
        "available": _NAUTOBOT_NAUTOBOT_AVAILABLE,
        "load_error": _NAUTOBOT_NAUTOBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nautobot_nautobot_available",
            "nautobot_nautobot_memory_add",
            "nautobot_nautobot_memory_search",
        ],
    }


__all__ = [
    "is_nautobot_nautobot_available",
    "nautobot_nautobot_memory_add",
    "nautobot_nautobot_memory_search",
    "nautobot_nautobot_get_info",
]

if _NAUTOBOT_NAUTOBOT_AVAILABLE:
    _logger.info("nautobot/nautobot adapter configured")
else:
    _logger.debug("nautobot/nautobot adapter not configured")
