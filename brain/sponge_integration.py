"""sponge integration for OKTIMAS.

sponge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/go-dev-frame/sponge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPONGE_URL',)
_SPONGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPONGE_ENDPOINT = _val
        break
_SPONGE_AVAILABLE = bool(_SPONGE_ENDPOINT)
_SPONGE_IMPORT_ERROR = None if _SPONGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sponge adapter"
)


_logger = logging.getLogger("oktimas.sponge")


def is_sponge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPONGE_AVAILABLE


def sponge_memory_add(text: str, namespace: str = "sponge") -> str:
    """Store a note in the OKTIMAS memory layer under the sponge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sponge_memory_search(query: str, namespace: str = "sponge", k: int = 3) -> list:
    """Search OKTIMAS memory for sponge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sponge_get_info() -> dict:
    """Return sponge integration info for discovery/registry."""
    return {
        "name": "sponge",
        "repo": "https://github.com/go-dev-frame/sponge",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPONGE_AVAILABLE,
        "load_error": _SPONGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sponge_available",
            "sponge_memory_add",
            "sponge_memory_search",
        ],
    }


__all__ = [
    "is_sponge_available",
    "sponge_memory_add",
    "sponge_memory_search",
    "sponge_get_info",
]

if _SPONGE_AVAILABLE:
    _logger.info("sponge adapter configured")
else:
    _logger.debug("sponge adapter not configured")
