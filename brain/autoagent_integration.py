"""AutoAgent integration for OKTIMAS.

AutoAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkuds/autoagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOAGENT_URL',)
_AUTOAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOAGENT_ENDPOINT = _val
        break
_AUTOAGENT_AVAILABLE = bool(_AUTOAGENT_ENDPOINT)
_AUTOAGENT_IMPORT_ERROR = None if _AUTOAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoAgent adapter"
)


_logger = logging.getLogger("oktimas.autoagent")


def is_autoagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOAGENT_AVAILABLE


def autoagent_memory_add(text: str, namespace: str = "autoagent") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoagent_memory_search(query: str, namespace: str = "autoagent", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoagent_get_info() -> dict:
    """Return AutoAgent integration info for discovery/registry."""
    return {
        "name": "AutoAgent",
        "repo": "https://github.com/hkuds/autoagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOAGENT_AVAILABLE,
        "load_error": _AUTOAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoagent_available",
            "autoagent_memory_add",
            "autoagent_memory_search",
        ],
    }


__all__ = [
    "is_autoagent_available",
    "autoagent_memory_add",
    "autoagent_memory_search",
    "autoagent_get_info",
]

if _AUTOAGENT_AVAILABLE:
    _logger.info("AutoAgent adapter configured")
else:
    _logger.debug("AutoAgent adapter not configured")
