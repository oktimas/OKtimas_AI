"""SuperClaude Framework integration for OKTIMAS.

SuperClaude Framework (MIT) [B113] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SuperClaude-Org/SuperClaude_Framework

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUPERCLAUDE_DIR',)
_SUPERCLAUDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUPERCLAUDE_ENDPOINT = _val
        break
_SUPERCLAUDE_AVAILABLE = bool(_SUPERCLAUDE_ENDPOINT)
_SUPERCLAUDE_IMPORT_ERROR = None if _SUPERCLAUDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SuperClaude Framework adapter"
)


_logger = logging.getLogger("oktimas.superclaude")


def is_superclaude_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUPERCLAUDE_AVAILABLE


def superclaude_memory_add(text: str, namespace: str = "superclaude") -> str:
    """Store a note in the OKTIMAS memory layer under the SuperClaude Framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def superclaude_memory_search(query: str, namespace: str = "superclaude", k: int = 3) -> list:
    """Search OKTIMAS memory for SuperClaude Framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def superclaude_get_info() -> dict:
    """Return SuperClaude Framework integration info for discovery/registry."""
    return {
        "name": "SuperClaude Framework",
        "repo": "https://github.com/SuperClaude-Org/SuperClaude_Framework",
        "license": "MIT",
        "kind": "adapter",
        "available": _SUPERCLAUDE_AVAILABLE,
        "load_error": _SUPERCLAUDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_superclaude_available",
            "superclaude_memory_add",
            "superclaude_memory_search",
        ],
    }


__all__ = [
    "is_superclaude_available",
    "superclaude_memory_add",
    "superclaude_memory_search",
    "superclaude_get_info",
]

if _SUPERCLAUDE_AVAILABLE:
    _logger.info("SuperClaude Framework adapter configured")
else:
    _logger.debug("SuperClaude Framework adapter not configured")
