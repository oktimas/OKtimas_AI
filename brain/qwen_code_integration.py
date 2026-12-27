"""Qwen Code integration for OKTIMAS.

Qwen Code (unverified) [299] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/QwenLM/qwen-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWEN_CODE_URL',)
_QWEN_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWEN_CODE_ENDPOINT = _val
        break
_QWEN_CODE_AVAILABLE = bool(_QWEN_CODE_ENDPOINT)
_QWEN_CODE_IMPORT_ERROR = None if _QWEN_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qwen Code adapter"
)


_logger = logging.getLogger("oktimas.qwen_code")


def is_qwen_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWEN_CODE_AVAILABLE


def qwen_code_memory_add(text: str, namespace: str = "qwen_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen_code_memory_search(query: str, namespace: str = "qwen_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen_code_get_info() -> dict:
    """Return Qwen Code integration info for discovery/registry."""
    return {
        "name": "Qwen Code",
        "repo": "https://github.com/QwenLM/qwen-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _QWEN_CODE_AVAILABLE,
        "load_error": _QWEN_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwen_code_available",
            "qwen_code_memory_add",
            "qwen_code_memory_search",
        ],
    }


__all__ = [
    "is_qwen_code_available",
    "qwen_code_memory_add",
    "qwen_code_memory_search",
    "qwen_code_get_info",
]

if _QWEN_CODE_AVAILABLE:
    _logger.info("Qwen Code adapter configured")
else:
    _logger.debug("Qwen Code adapter not configured")
