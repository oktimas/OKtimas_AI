"""Meditron integration for OKTIMAS.

Meditron (unverified) [968] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/epfLLM/meditron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MEDITRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEDITRON_ENDPOINT = _val
        break
_MEDITRON_AVAILABLE = bool(_MEDITRON_ENDPOINT)
_MEDITRON_IMPORT_ERROR = None if _MEDITRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Meditron adapter"
)


_logger = logging.getLogger("oktimas.meditron")


def is_meditron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEDITRON_AVAILABLE


def meditron_memory_add(text: str, namespace: str = "meditron") -> str:
    """Store a note in the OKTIMAS memory layer under the Meditron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meditron_memory_search(query: str, namespace: str = "meditron", k: int = 3) -> list:
    """Search OKTIMAS memory for Meditron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meditron_get_info() -> dict:
    """Return Meditron integration info for discovery/registry."""
    return {
        "name": "Meditron",
        "repo": "https://github.com/epfLLM/meditron",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEDITRON_AVAILABLE,
        "load_error": _MEDITRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meditron_available",
            "meditron_memory_add",
            "meditron_memory_search",
        ],
    }


__all__ = [
    "is_meditron_available",
    "meditron_memory_add",
    "meditron_memory_search",
    "meditron_get_info",
]

if _MEDITRON_AVAILABLE:
    _logger.info("Meditron adapter configured")
else:
    _logger.debug("Meditron adapter not configured")
