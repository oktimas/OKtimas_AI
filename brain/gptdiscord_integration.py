"""GPTDiscord integration for OKTIMAS.

GPTDiscord (MIT) [43] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kav-K/GPTDiscord

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPTDISCORD_URL',)
_GPTDISCORD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPTDISCORD_ENDPOINT = _val
        break
_GPTDISCORD_AVAILABLE = bool(_GPTDISCORD_ENDPOINT)
_GPTDISCORD_IMPORT_ERROR = None if _GPTDISCORD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPTDiscord adapter"
)


_logger = logging.getLogger("oktimas.gptdiscord")


def is_gptdiscord_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPTDISCORD_AVAILABLE


def gptdiscord_memory_add(text: str, namespace: str = "gptdiscord") -> str:
    """Store a note in the OKTIMAS memory layer under the GPTDiscord namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gptdiscord_memory_search(query: str, namespace: str = "gptdiscord", k: int = 3) -> list:
    """Search OKTIMAS memory for GPTDiscord notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gptdiscord_get_info() -> dict:
    """Return GPTDiscord integration info for discovery/registry."""
    return {
        "name": "GPTDiscord",
        "repo": "https://github.com/Kav-K/GPTDiscord",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPTDISCORD_AVAILABLE,
        "load_error": _GPTDISCORD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gptdiscord_available",
            "gptdiscord_memory_add",
            "gptdiscord_memory_search",
        ],
    }


__all__ = [
    "is_gptdiscord_available",
    "gptdiscord_memory_add",
    "gptdiscord_memory_search",
    "gptdiscord_get_info",
]

if _GPTDISCORD_AVAILABLE:
    _logger.info("GPTDiscord adapter configured")
else:
    _logger.debug("GPTDiscord adapter not configured")
