"""BossHunter integration for OKTIMAS.

BossHunter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shengjidaguai-china/bosshunter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOSSHUNTER_URL',)
_BOSSHUNTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOSSHUNTER_ENDPOINT = _val
        break
_BOSSHUNTER_AVAILABLE = bool(_BOSSHUNTER_ENDPOINT)
_BOSSHUNTER_IMPORT_ERROR = None if _BOSSHUNTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BossHunter adapter"
)


_logger = logging.getLogger("oktimas.bosshunter")


def is_bosshunter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOSSHUNTER_AVAILABLE


def bosshunter_memory_add(text: str, namespace: str = "bosshunter") -> str:
    """Store a note in the OKTIMAS memory layer under the BossHunter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bosshunter_memory_search(query: str, namespace: str = "bosshunter", k: int = 3) -> list:
    """Search OKTIMAS memory for BossHunter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bosshunter_get_info() -> dict:
    """Return BossHunter integration info for discovery/registry."""
    return {
        "name": "BossHunter",
        "repo": "https://github.com/shengjidaguai-china/bosshunter",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOSSHUNTER_AVAILABLE,
        "load_error": _BOSSHUNTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bosshunter_available",
            "bosshunter_memory_add",
            "bosshunter_memory_search",
        ],
    }


__all__ = [
    "is_bosshunter_available",
    "bosshunter_memory_add",
    "bosshunter_memory_search",
    "bosshunter_get_info",
]

if _BOSSHUNTER_AVAILABLE:
    _logger.info("BossHunter adapter configured")
else:
    _logger.debug("BossHunter adapter not configured")
