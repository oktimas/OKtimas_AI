"""minGPT integration for OKTIMAS.

minGPT (MIT) [B180] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/karpathy/minGPT

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINGPT_DIR',)
_MINGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINGPT_ENDPOINT = _val
        break
_MINGPT_AVAILABLE = bool(_MINGPT_ENDPOINT)
_MINGPT_IMPORT_ERROR = None if _MINGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the minGPT adapter"
)


_logger = logging.getLogger("oktimas.mingpt")


def is_mingpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINGPT_AVAILABLE


def mingpt_memory_add(text: str, namespace: str = "mingpt") -> str:
    """Store a note in the OKTIMAS memory layer under the minGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mingpt_memory_search(query: str, namespace: str = "mingpt", k: int = 3) -> list:
    """Search OKTIMAS memory for minGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mingpt_get_info() -> dict:
    """Return minGPT integration info for discovery/registry."""
    return {
        "name": "minGPT",
        "repo": "https://github.com/karpathy/minGPT",
        "license": "MIT",
        "kind": "adapter",
        "available": _MINGPT_AVAILABLE,
        "load_error": _MINGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mingpt_available",
            "mingpt_memory_add",
            "mingpt_memory_search",
        ],
    }


__all__ = [
    "is_mingpt_available",
    "mingpt_memory_add",
    "mingpt_memory_search",
    "mingpt_get_info",
]

if _MINGPT_AVAILABLE:
    _logger.info("minGPT adapter configured")
else:
    _logger.debug("minGPT adapter not configured")
