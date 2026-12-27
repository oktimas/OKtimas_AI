"""PreferredAI/cornac integration for OKTIMAS.

PreferredAI/cornac (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PreferredAI/cornac

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PREFERREDAI_CORNAC_URL',)
_PREFERREDAI_CORNAC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PREFERREDAI_CORNAC_ENDPOINT = _val
        break
_PREFERREDAI_CORNAC_AVAILABLE = bool(_PREFERREDAI_CORNAC_ENDPOINT)
_PREFERREDAI_CORNAC_IMPORT_ERROR = None if _PREFERREDAI_CORNAC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PreferredAI/cornac adapter"
)


_logger = logging.getLogger("oktimas.preferredai_cornac")


def is_preferredai_cornac_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PREFERREDAI_CORNAC_AVAILABLE


def preferredai_cornac_memory_add(text: str, namespace: str = "preferredai_cornac") -> str:
    """Store a note in the OKTIMAS memory layer under the PreferredAI/cornac namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def preferredai_cornac_memory_search(query: str, namespace: str = "preferredai_cornac", k: int = 3) -> list:
    """Search OKTIMAS memory for PreferredAI/cornac notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def preferredai_cornac_get_info() -> dict:
    """Return PreferredAI/cornac integration info for discovery/registry."""
    return {
        "name": "PreferredAI/cornac",
        "repo": "https://github.com/PreferredAI/cornac",
        "license": "unverified",
        "kind": "adapter",
        "available": _PREFERREDAI_CORNAC_AVAILABLE,
        "load_error": _PREFERREDAI_CORNAC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_preferredai_cornac_available",
            "preferredai_cornac_memory_add",
            "preferredai_cornac_memory_search",
        ],
    }


__all__ = [
    "is_preferredai_cornac_available",
    "preferredai_cornac_memory_add",
    "preferredai_cornac_memory_search",
    "preferredai_cornac_get_info",
]

if _PREFERREDAI_CORNAC_AVAILABLE:
    _logger.info("PreferredAI/cornac adapter configured")
else:
    _logger.debug("PreferredAI/cornac adapter not configured")
