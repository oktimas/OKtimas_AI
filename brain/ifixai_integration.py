"""iFixAi integration for OKTIMAS.

iFixAi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ifixai-ai/iFixAi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IFIXAI_URL',)
_IFIXAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IFIXAI_ENDPOINT = _val
        break
_IFIXAI_AVAILABLE = bool(_IFIXAI_ENDPOINT)
_IFIXAI_IMPORT_ERROR = None if _IFIXAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iFixAi adapter"
)


_logger = logging.getLogger("oktimas.ifixai")


def is_ifixai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IFIXAI_AVAILABLE


def ifixai_memory_add(text: str, namespace: str = "ifixai") -> str:
    """Store a note in the OKTIMAS memory layer under the iFixAi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ifixai_memory_search(query: str, namespace: str = "ifixai", k: int = 3) -> list:
    """Search OKTIMAS memory for iFixAi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ifixai_get_info() -> dict:
    """Return iFixAi integration info for discovery/registry."""
    return {
        "name": "iFixAi",
        "repo": "https://github.com/ifixai-ai/iFixAi",
        "license": "unverified",
        "kind": "adapter",
        "available": _IFIXAI_AVAILABLE,
        "load_error": _IFIXAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ifixai_available",
            "ifixai_memory_add",
            "ifixai_memory_search",
        ],
    }


__all__ = [
    "is_ifixai_available",
    "ifixai_memory_add",
    "ifixai_memory_search",
    "ifixai_get_info",
]

if _IFIXAI_AVAILABLE:
    _logger.info("iFixAi adapter configured")
else:
    _logger.debug("iFixAi adapter not configured")
