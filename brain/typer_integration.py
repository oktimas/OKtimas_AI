"""typer integration for OKTIMAS.

typer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastapi/typer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TYPER_URL',)
_TYPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPER_ENDPOINT = _val
        break
_TYPER_AVAILABLE = bool(_TYPER_ENDPOINT)
_TYPER_IMPORT_ERROR = None if _TYPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the typer adapter"
)


_logger = logging.getLogger("oktimas.typer")


def is_typer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPER_AVAILABLE


def typer_memory_add(text: str, namespace: str = "typer") -> str:
    """Store a note in the OKTIMAS memory layer under the typer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typer_memory_search(query: str, namespace: str = "typer", k: int = 3) -> list:
    """Search OKTIMAS memory for typer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typer_get_info() -> dict:
    """Return typer integration info for discovery/registry."""
    return {
        "name": "typer",
        "repo": "https://github.com/fastapi/typer",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPER_AVAILABLE,
        "load_error": _TYPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typer_available",
            "typer_memory_add",
            "typer_memory_search",
        ],
    }


__all__ = [
    "is_typer_available",
    "typer_memory_add",
    "typer_memory_search",
    "typer_get_info",
]

if _TYPER_AVAILABLE:
    _logger.info("typer adapter configured")
else:
    _logger.debug("typer adapter not configured")
