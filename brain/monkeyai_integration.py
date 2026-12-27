"""MonkeyAI integration for OKTIMAS.

MonkeyAI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chaitin/monkeyai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MONKEYAI_URL',)
_MONKEYAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MONKEYAI_ENDPOINT = _val
        break
_MONKEYAI_AVAILABLE = bool(_MONKEYAI_ENDPOINT)
_MONKEYAI_IMPORT_ERROR = None if _MONKEYAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MonkeyAI adapter"
)


_logger = logging.getLogger("oktimas.monkeyai")


def is_monkeyai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MONKEYAI_AVAILABLE


def monkeyai_memory_add(text: str, namespace: str = "monkeyai") -> str:
    """Store a note in the OKTIMAS memory layer under the MonkeyAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def monkeyai_memory_search(query: str, namespace: str = "monkeyai", k: int = 3) -> list:
    """Search OKTIMAS memory for MonkeyAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def monkeyai_get_info() -> dict:
    """Return MonkeyAI integration info for discovery/registry."""
    return {
        "name": "MonkeyAI",
        "repo": "https://github.com/chaitin/monkeyai",
        "license": "unverified",
        "kind": "adapter",
        "available": _MONKEYAI_AVAILABLE,
        "load_error": _MONKEYAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_monkeyai_available",
            "monkeyai_memory_add",
            "monkeyai_memory_search",
        ],
    }


__all__ = [
    "is_monkeyai_available",
    "monkeyai_memory_add",
    "monkeyai_memory_search",
    "monkeyai_get_info",
]

if _MONKEYAI_AVAILABLE:
    _logger.info("MonkeyAI adapter configured")
else:
    _logger.debug("MonkeyAI adapter not configured")
