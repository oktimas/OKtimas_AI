"""deepchat integration for OKTIMAS.

deepchat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thinkinaixyz/deepchat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPCHAT_URL',)
_DEEPCHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPCHAT_ENDPOINT = _val
        break
_DEEPCHAT_AVAILABLE = bool(_DEEPCHAT_ENDPOINT)
_DEEPCHAT_IMPORT_ERROR = None if _DEEPCHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deepchat adapter"
)


_logger = logging.getLogger("oktimas.deepchat")


def is_deepchat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPCHAT_AVAILABLE


def deepchat_memory_add(text: str, namespace: str = "deepchat") -> str:
    """Store a note in the OKTIMAS memory layer under the deepchat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepchat_memory_search(query: str, namespace: str = "deepchat", k: int = 3) -> list:
    """Search OKTIMAS memory for deepchat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepchat_get_info() -> dict:
    """Return deepchat integration info for discovery/registry."""
    return {
        "name": "deepchat",
        "repo": "https://github.com/thinkinaixyz/deepchat",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPCHAT_AVAILABLE,
        "load_error": _DEEPCHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepchat_available",
            "deepchat_memory_add",
            "deepchat_memory_search",
        ],
    }


__all__ = [
    "is_deepchat_available",
    "deepchat_memory_add",
    "deepchat_memory_search",
    "deepchat_get_info",
]

if _DEEPCHAT_AVAILABLE:
    _logger.info("deepchat adapter configured")
else:
    _logger.debug("deepchat adapter not configured")
