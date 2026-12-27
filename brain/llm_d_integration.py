"""llm-d integration for OKTIMAS.

llm-d (unverified) [349] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/llm-d/llm-d

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_D_URL',)
_LLM_D_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_D_ENDPOINT = _val
        break
_LLM_D_AVAILABLE = bool(_LLM_D_ENDPOINT)
_LLM_D_IMPORT_ERROR = None if _LLM_D_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm-d adapter"
)


_logger = logging.getLogger("oktimas.llm_d")


def is_llm_d_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_D_AVAILABLE


def llm_d_memory_add(text: str, namespace: str = "llm_d") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-d namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_d_memory_search(query: str, namespace: str = "llm_d", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-d notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_d_get_info() -> dict:
    """Return llm-d integration info for discovery/registry."""
    return {
        "name": "llm-d",
        "repo": "https://github.com/llm-d/llm-d",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_D_AVAILABLE,
        "load_error": _LLM_D_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_d_available",
            "llm_d_memory_add",
            "llm_d_memory_search",
        ],
    }


__all__ = [
    "is_llm_d_available",
    "llm_d_memory_add",
    "llm_d_memory_search",
    "llm_d_get_info",
]

if _LLM_D_AVAILABLE:
    _logger.info("llm-d adapter configured")
else:
    _logger.debug("llm-d adapter not configured")
