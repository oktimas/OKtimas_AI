"""vanilla/vanilla integration for OKTIMAS.

vanilla/vanilla (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vanilla/vanilla

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VANILLA_VANILLA_URL',)
_VANILLA_VANILLA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VANILLA_VANILLA_ENDPOINT = _val
        break
_VANILLA_VANILLA_AVAILABLE = bool(_VANILLA_VANILLA_ENDPOINT)
_VANILLA_VANILLA_IMPORT_ERROR = None if _VANILLA_VANILLA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vanilla/vanilla adapter"
)


_logger = logging.getLogger("oktimas.vanilla_vanilla")


def is_vanilla_vanilla_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VANILLA_VANILLA_AVAILABLE


def vanilla_vanilla_memory_add(text: str, namespace: str = "vanilla_vanilla") -> str:
    """Store a note in the OKTIMAS memory layer under the vanilla/vanilla namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vanilla_vanilla_memory_search(query: str, namespace: str = "vanilla_vanilla", k: int = 3) -> list:
    """Search OKTIMAS memory for vanilla/vanilla notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vanilla_vanilla_get_info() -> dict:
    """Return vanilla/vanilla integration info for discovery/registry."""
    return {
        "name": "vanilla/vanilla",
        "repo": "https://github.com/vanilla/vanilla",
        "license": "unverified",
        "kind": "adapter",
        "available": _VANILLA_VANILLA_AVAILABLE,
        "load_error": _VANILLA_VANILLA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vanilla_vanilla_available",
            "vanilla_vanilla_memory_add",
            "vanilla_vanilla_memory_search",
        ],
    }


__all__ = [
    "is_vanilla_vanilla_available",
    "vanilla_vanilla_memory_add",
    "vanilla_vanilla_memory_search",
    "vanilla_vanilla_get_info",
]

if _VANILLA_VANILLA_AVAILABLE:
    _logger.info("vanilla/vanilla adapter configured")
else:
    _logger.debug("vanilla/vanilla adapter not configured")
