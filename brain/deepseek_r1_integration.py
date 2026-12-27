"""DeepSeek-R1 integration for OKTIMAS.

DeepSeek-R1 (MIT) [B150] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/DeepSeek-R1

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPSEEK_R1_DIR',)
_DEEPSEEK_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPSEEK_R1_ENDPOINT = _val
        break
_DEEPSEEK_R1_AVAILABLE = bool(_DEEPSEEK_R1_ENDPOINT)
_DEEPSEEK_R1_IMPORT_ERROR = None if _DEEPSEEK_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepSeek-R1 adapter"
)


_logger = logging.getLogger("oktimas.deepseek_r1")


def is_deepseek_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPSEEK_R1_AVAILABLE


def deepseek_r1_memory_add(text: str, namespace: str = "deepseek_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepSeek-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepseek_r1_memory_search(query: str, namespace: str = "deepseek_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepSeek-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepseek_r1_get_info() -> dict:
    """Return DeepSeek-R1 integration info for discovery/registry."""
    return {
        "name": "DeepSeek-R1",
        "repo": "https://github.com/deepseek-ai/DeepSeek-R1",
        "license": "MIT",
        "kind": "adapter",
        "available": _DEEPSEEK_R1_AVAILABLE,
        "load_error": _DEEPSEEK_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepseek_r1_available",
            "deepseek_r1_memory_add",
            "deepseek_r1_memory_search",
        ],
    }


__all__ = [
    "is_deepseek_r1_available",
    "deepseek_r1_memory_add",
    "deepseek_r1_memory_search",
    "deepseek_r1_get_info",
]

if _DEEPSEEK_R1_AVAILABLE:
    _logger.info("DeepSeek-R1 adapter configured")
else:
    _logger.debug("DeepSeek-R1 adapter not configured")
