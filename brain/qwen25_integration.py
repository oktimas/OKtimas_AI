"""Qwen2.5 integration for OKTIMAS.

Qwen2.5 (Apache-2.0) [B151] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen2.5

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN25_DIR',)
_QWEN25_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN25_ENDPOINT = _val
        break
_QWEN25_AVAILABLE = bool(_QWEN25_ENDPOINT)
_QWEN25_IMPORT_ERROR = None if _QWEN25_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen2.5 adapter"
)


_logger = logging.getLogger("oktimas.qwen25")


def is_qwen25_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN25_AVAILABLE


def qwen25_memory_add(text: str, namespace: str = "qwen25") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen2.5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen25_memory_search(query: str, namespace: str = "qwen25", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen2.5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen25_get_info() -> dict:
    """Return Qwen2.5 integration info for discovery/registry."""
    return {
        "name": "Qwen2.5",
        "repo": "https://github.com/QwenLM/Qwen2.5",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QWEN25_AVAILABLE,
        "load_error": _QWEN25_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen25_available",
            "qwen25_memory_add",
            "qwen25_memory_search",
        ],
    }


__all__ = [
    "is_qwen25_available",
    "qwen25_memory_add",
    "qwen25_memory_search",
    "qwen25_get_info",
]

if _QWEN25_AVAILABLE:
    _logger.info("Qwen2.5 adapter configured")
else:
    _logger.debug("Qwen2.5 adapter not configured")
