"""stagewise integration for OKTIMAS.

stagewise (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stagewise-io/stagewise

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STAGEWISE_URL',)
_STAGEWISE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STAGEWISE_ENDPOINT = _val
        break
_STAGEWISE_AVAILABLE = bool(_STAGEWISE_ENDPOINT)
_STAGEWISE_IMPORT_ERROR = None if _STAGEWISE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stagewise adapter"
)


_logger = logging.getLogger("oktimas.stagewise")


def is_stagewise_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STAGEWISE_AVAILABLE


def stagewise_memory_add(text: str, namespace: str = "stagewise") -> str:
    """Store a note in the OKTIMAS memory layer under the stagewise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stagewise_memory_search(query: str, namespace: str = "stagewise", k: int = 3) -> list:
    """Search OKTIMAS memory for stagewise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stagewise_get_info() -> dict:
    """Return stagewise integration info for discovery/registry."""
    return {
        "name": "stagewise",
        "repo": "https://github.com/stagewise-io/stagewise",
        "license": "unverified",
        "kind": "adapter",
        "available": _STAGEWISE_AVAILABLE,
        "load_error": _STAGEWISE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stagewise_available",
            "stagewise_memory_add",
            "stagewise_memory_search",
        ],
    }


__all__ = [
    "is_stagewise_available",
    "stagewise_memory_add",
    "stagewise_memory_search",
    "stagewise_get_info",
]

if _STAGEWISE_AVAILABLE:
    _logger.info("stagewise adapter configured")
else:
    _logger.debug("stagewise adapter not configured")
