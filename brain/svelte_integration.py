"""Svelte integration for OKTIMAS.

Svelte (unverified) [492] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sveltejs/svelte

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SVELTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SVELTE_ENDPOINT = _val
        break
_SVELTE_AVAILABLE = bool(_SVELTE_ENDPOINT)
_SVELTE_IMPORT_ERROR = None if _SVELTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Svelte adapter"
)


_logger = logging.getLogger("oktimas.svelte")


def is_svelte_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SVELTE_AVAILABLE


def svelte_memory_add(text: str, namespace: str = "svelte") -> str:
    """Store a note in the OKTIMAS memory layer under the Svelte namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def svelte_memory_search(query: str, namespace: str = "svelte", k: int = 3) -> list:
    """Search OKTIMAS memory for Svelte notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def svelte_get_info() -> dict:
    """Return Svelte integration info for discovery/registry."""
    return {
        "name": "Svelte",
        "repo": "https://github.com/sveltejs/svelte",
        "license": "unverified",
        "kind": "adapter",
        "available": _SVELTE_AVAILABLE,
        "load_error": _SVELTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_svelte_available",
            "svelte_memory_add",
            "svelte_memory_search",
        ],
    }


__all__ = [
    "is_svelte_available",
    "svelte_memory_add",
    "svelte_memory_search",
    "svelte_get_info",
]

if _SVELTE_AVAILABLE:
    _logger.info("Svelte adapter configured")
else:
    _logger.debug("Svelte adapter not configured")
