"""deepseek-harness integration for OKTIMAS.

deepseek-harness (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/deepseek-harness

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPSEEK_AI_DEEPSEEK_HARNESS_URL',)
_DEEPSEEK_AI_DEEPSEEK_HARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPSEEK_AI_DEEPSEEK_HARNESS_ENDPOINT = _val
        break
_DEEPSEEK_AI_DEEPSEEK_HARNESS_AVAILABLE = bool(_DEEPSEEK_AI_DEEPSEEK_HARNESS_ENDPOINT)
_DEEPSEEK_AI_DEEPSEEK_HARNESS_IMPORT_ERROR = None if _DEEPSEEK_AI_DEEPSEEK_HARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deepseek-harness adapter"
)


_logger = logging.getLogger("oktimas.deepseek_ai_deepseek_harness")


def is_deepseek_ai_deepseek_harness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPSEEK_AI_DEEPSEEK_HARNESS_AVAILABLE


def deepseek_ai_deepseek_harness_memory_add(text: str, namespace: str = "deepseek_ai_deepseek_harness") -> str:
    """Store a note in the OKTIMAS memory layer under the deepseek-harness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepseek_ai_deepseek_harness_memory_search(query: str, namespace: str = "deepseek_ai_deepseek_harness", k: int = 3) -> list:
    """Search OKTIMAS memory for deepseek-harness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepseek_ai_deepseek_harness_get_info() -> dict:
    """Return deepseek-harness integration info for discovery/registry."""
    return {
        "name": "deepseek-harness",
        "repo": "https://github.com/deepseek-ai/deepseek-harness",
        "license": "MIT",
        "kind": "adapter",
        "available": _DEEPSEEK_AI_DEEPSEEK_HARNESS_AVAILABLE,
        "load_error": _DEEPSEEK_AI_DEEPSEEK_HARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepseek_ai_deepseek_harness_available",
            "deepseek_ai_deepseek_harness_memory_add",
            "deepseek_ai_deepseek_harness_memory_search",
        ],
    }


__all__ = [
    "is_deepseek_ai_deepseek_harness_available",
    "deepseek_ai_deepseek_harness_memory_add",
    "deepseek_ai_deepseek_harness_memory_search",
    "deepseek_ai_deepseek_harness_get_info",
]

if _DEEPSEEK_AI_DEEPSEEK_HARNESS_AVAILABLE:
    _logger.info("deepseek-harness adapter configured")
else:
    _logger.debug("deepseek-harness adapter not configured")
