"""DeepSeek-VL2 integration for OKTIMAS.

DeepSeek-VL2 (unverified) [98] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/DeepSeek-VL2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPSEEK_VL2_URL',)
_DEEPSEEK_VL2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPSEEK_VL2_ENDPOINT = _val
        break
_DEEPSEEK_VL2_AVAILABLE = bool(_DEEPSEEK_VL2_ENDPOINT)
_DEEPSEEK_VL2_IMPORT_ERROR = None if _DEEPSEEK_VL2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepSeek-VL2 adapter"
)


_logger = logging.getLogger("oktimas.deepseek_vl2")


def is_deepseek_vl2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPSEEK_VL2_AVAILABLE


def deepseek_vl2_memory_add(text: str, namespace: str = "deepseek_vl2") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepSeek-VL2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepseek_vl2_memory_search(query: str, namespace: str = "deepseek_vl2", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepSeek-VL2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepseek_vl2_get_info() -> dict:
    """Return DeepSeek-VL2 integration info for discovery/registry."""
    return {
        "name": "DeepSeek-VL2",
        "repo": "https://github.com/deepseek-ai/DeepSeek-VL2",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPSEEK_VL2_AVAILABLE,
        "load_error": _DEEPSEEK_VL2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepseek_vl2_available",
            "deepseek_vl2_memory_add",
            "deepseek_vl2_memory_search",
        ],
    }


__all__ = [
    "is_deepseek_vl2_available",
    "deepseek_vl2_memory_add",
    "deepseek_vl2_memory_search",
    "deepseek_vl2_get_info",
]

if _DEEPSEEK_VL2_AVAILABLE:
    _logger.info("DeepSeek-VL2 adapter configured")
else:
    _logger.debug("DeepSeek-VL2 adapter not configured")
