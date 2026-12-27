"""LanguageBind integration for OKTIMAS.

LanguageBind (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pku-yuangroup/languagebind

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LANGUAGEBIND_URL',)
_LANGUAGEBIND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LANGUAGEBIND_ENDPOINT = _val
        break
_LANGUAGEBIND_AVAILABLE = bool(_LANGUAGEBIND_ENDPOINT)
_LANGUAGEBIND_IMPORT_ERROR = None if _LANGUAGEBIND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LanguageBind adapter"
)


_logger = logging.getLogger("oktimas.languagebind")


def is_languagebind_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LANGUAGEBIND_AVAILABLE


def languagebind_memory_add(text: str, namespace: str = "languagebind") -> str:
    """Store a note in the OKTIMAS memory layer under the LanguageBind namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def languagebind_memory_search(query: str, namespace: str = "languagebind", k: int = 3) -> list:
    """Search OKTIMAS memory for LanguageBind notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def languagebind_get_info() -> dict:
    """Return LanguageBind integration info for discovery/registry."""
    return {
        "name": "LanguageBind",
        "repo": "https://github.com/pku-yuangroup/languagebind",
        "license": "unverified",
        "kind": "adapter",
        "available": _LANGUAGEBIND_AVAILABLE,
        "load_error": _LANGUAGEBIND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_languagebind_available",
            "languagebind_memory_add",
            "languagebind_memory_search",
        ],
    }


__all__ = [
    "is_languagebind_available",
    "languagebind_memory_add",
    "languagebind_memory_search",
    "languagebind_get_info",
]

if _LANGUAGEBIND_AVAILABLE:
    _logger.info("LanguageBind adapter configured")
else:
    _logger.debug("LanguageBind adapter not configured")
