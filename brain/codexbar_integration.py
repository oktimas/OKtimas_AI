"""CodexBar integration for OKTIMAS.

CodexBar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/steipete/CodexBar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEXBAR_URL',)
_CODEXBAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEXBAR_ENDPOINT = _val
        break
_CODEXBAR_AVAILABLE = bool(_CODEXBAR_ENDPOINT)
_CODEXBAR_IMPORT_ERROR = None if _CODEXBAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CodexBar adapter"
)


_logger = logging.getLogger("oktimas.codexbar")


def is_codexbar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEXBAR_AVAILABLE


def codexbar_memory_add(text: str, namespace: str = "codexbar") -> str:
    """Store a note in the OKTIMAS memory layer under the CodexBar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codexbar_memory_search(query: str, namespace: str = "codexbar", k: int = 3) -> list:
    """Search OKTIMAS memory for CodexBar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codexbar_get_info() -> dict:
    """Return CodexBar integration info for discovery/registry."""
    return {
        "name": "CodexBar",
        "repo": "https://github.com/steipete/CodexBar",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEXBAR_AVAILABLE,
        "load_error": _CODEXBAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codexbar_available",
            "codexbar_memory_add",
            "codexbar_memory_search",
        ],
    }


__all__ = [
    "is_codexbar_available",
    "codexbar_memory_add",
    "codexbar_memory_search",
    "codexbar_get_info",
]

if _CODEXBAR_AVAILABLE:
    _logger.info("CodexBar adapter configured")
else:
    _logger.debug("CodexBar adapter not configured")
