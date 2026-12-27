"""Tailwind CSS integration for OKTIMAS.

Tailwind CSS (unverified) [497] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tailwindlabs/tailwindcss

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TAILWINDCSS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAILWINDCSS_ENDPOINT = _val
        break
_TAILWINDCSS_AVAILABLE = bool(_TAILWINDCSS_ENDPOINT)
_TAILWINDCSS_IMPORT_ERROR = None if _TAILWINDCSS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tailwind CSS adapter"
)


_logger = logging.getLogger("oktimas.tailwindcss")


def is_tailwindcss_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAILWINDCSS_AVAILABLE


def tailwindcss_memory_add(text: str, namespace: str = "tailwindcss") -> str:
    """Store a note in the OKTIMAS memory layer under the Tailwind CSS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tailwindcss_memory_search(query: str, namespace: str = "tailwindcss", k: int = 3) -> list:
    """Search OKTIMAS memory for Tailwind CSS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tailwindcss_get_info() -> dict:
    """Return Tailwind CSS integration info for discovery/registry."""
    return {
        "name": "Tailwind CSS",
        "repo": "https://github.com/tailwindlabs/tailwindcss",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAILWINDCSS_AVAILABLE,
        "load_error": _TAILWINDCSS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tailwindcss_available",
            "tailwindcss_memory_add",
            "tailwindcss_memory_search",
        ],
    }


__all__ = [
    "is_tailwindcss_available",
    "tailwindcss_memory_add",
    "tailwindcss_memory_search",
    "tailwindcss_get_info",
]

if _TAILWINDCSS_AVAILABLE:
    _logger.info("Tailwind CSS adapter configured")
else:
    _logger.debug("Tailwind CSS adapter not configured")
