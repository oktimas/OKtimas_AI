"""InsForge integration for OKTIMAS.

InsForge (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/insforge/insforge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INSFORGE_URL',)
_INSFORGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INSFORGE_ENDPOINT = _val
        break
_INSFORGE_AVAILABLE = bool(_INSFORGE_ENDPOINT)
_INSFORGE_IMPORT_ERROR = None if _INSFORGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the InsForge adapter"
)


_logger = logging.getLogger("oktimas.insforge")


def is_insforge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INSFORGE_AVAILABLE


def insforge_memory_add(text: str, namespace: str = "insforge") -> str:
    """Store a note in the OKTIMAS memory layer under the InsForge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def insforge_memory_search(query: str, namespace: str = "insforge", k: int = 3) -> list:
    """Search OKTIMAS memory for InsForge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def insforge_get_info() -> dict:
    """Return InsForge integration info for discovery/registry."""
    return {
        "name": "InsForge",
        "repo": "https://github.com/insforge/insforge",
        "license": "unverified",
        "kind": "adapter",
        "available": _INSFORGE_AVAILABLE,
        "load_error": _INSFORGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_insforge_available",
            "insforge_memory_add",
            "insforge_memory_search",
        ],
    }


__all__ = [
    "is_insforge_available",
    "insforge_memory_add",
    "insforge_memory_search",
    "insforge_get_info",
]

if _INSFORGE_AVAILABLE:
    _logger.info("InsForge adapter configured")
else:
    _logger.debug("InsForge adapter not configured")
