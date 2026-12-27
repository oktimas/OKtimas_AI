"""LoopForge integration for OKTIMAS.

LoopForge (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tencent/loopforge

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENCENT_LOOPFORGE_URL',)
_TENCENT_LOOPFORGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENCENT_LOOPFORGE_ENDPOINT = _val
        break
_TENCENT_LOOPFORGE_AVAILABLE = bool(_TENCENT_LOOPFORGE_ENDPOINT)
_TENCENT_LOOPFORGE_IMPORT_ERROR = None if _TENCENT_LOOPFORGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LoopForge adapter"
)


_logger = logging.getLogger("oktimas.tencent_loopforge")


def is_tencent_loopforge_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENCENT_LOOPFORGE_AVAILABLE


def tencent_loopforge_memory_add(text: str, namespace: str = "tencent_loopforge") -> str:
    """Store a note in the OKTIMAS memory layer under the LoopForge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tencent_loopforge_memory_search(query: str, namespace: str = "tencent_loopforge", k: int = 3) -> list:
    """Search OKTIMAS memory for LoopForge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tencent_loopforge_get_info() -> dict:
    """Return LoopForge integration info for discovery/registry."""
    return {
        "name": "LoopForge",
        "repo": "https://github.com/tencent/loopforge",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _TENCENT_LOOPFORGE_AVAILABLE,
        "load_error": _TENCENT_LOOPFORGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tencent_loopforge_available",
            "tencent_loopforge_memory_add",
            "tencent_loopforge_memory_search",
        ],
    }


__all__ = [
    "is_tencent_loopforge_available",
    "tencent_loopforge_memory_add",
    "tencent_loopforge_memory_search",
    "tencent_loopforge_get_info",
]

if _TENCENT_LOOPFORGE_AVAILABLE:
    _logger.info("LoopForge adapter configured")
else:
    _logger.debug("LoopForge adapter not configured")
