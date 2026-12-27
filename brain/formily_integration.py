"""Formily integration for OKTIMAS.

Formily (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/formily

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FORMILY_URL',)
_FORMILY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FORMILY_ENDPOINT = _val
        break
_FORMILY_AVAILABLE = bool(_FORMILY_ENDPOINT)
_FORMILY_IMPORT_ERROR = None if _FORMILY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Formily adapter"
)


_logger = logging.getLogger("oktimas.formily")


def is_formily_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FORMILY_AVAILABLE


def formily_memory_add(text: str, namespace: str = "formily") -> str:
    """Store a note in the OKTIMAS memory layer under the Formily namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def formily_memory_search(query: str, namespace: str = "formily", k: int = 3) -> list:
    """Search OKTIMAS memory for Formily notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def formily_get_info() -> dict:
    """Return Formily integration info for discovery/registry."""
    return {
        "name": "Formily",
        "repo": "https://github.com/alibaba/formily",
        "license": "unverified",
        "kind": "adapter",
        "available": _FORMILY_AVAILABLE,
        "load_error": _FORMILY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_formily_available",
            "formily_memory_add",
            "formily_memory_search",
        ],
    }


__all__ = [
    "is_formily_available",
    "formily_memory_add",
    "formily_memory_search",
    "formily_get_info",
]

if _FORMILY_AVAILABLE:
    _logger.info("Formily adapter configured")
else:
    _logger.debug("Formily adapter not configured")
