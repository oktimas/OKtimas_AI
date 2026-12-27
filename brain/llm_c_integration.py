"""llm.c integration for OKTIMAS.

llm.c (MIT) [B179] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/karpathy/llm.c

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLMC_DIR',)
_LLM_C_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_C_ENDPOINT = _val
        break
_LLM_C_AVAILABLE = bool(_LLM_C_ENDPOINT)
_LLM_C_IMPORT_ERROR = None if _LLM_C_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm.c adapter"
)


_logger = logging.getLogger("oktimas.llm_c")


def is_llm_c_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_C_AVAILABLE


def llm_c_memory_add(text: str, namespace: str = "llm_c") -> str:
    """Store a note in the OKTIMAS memory layer under the llm.c namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_c_memory_search(query: str, namespace: str = "llm_c", k: int = 3) -> list:
    """Search OKTIMAS memory for llm.c notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_c_get_info() -> dict:
    """Return llm.c integration info for discovery/registry."""
    return {
        "name": "llm.c",
        "repo": "https://github.com/karpathy/llm.c",
        "license": "MIT",
        "kind": "adapter",
        "available": _LLM_C_AVAILABLE,
        "load_error": _LLM_C_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_c_available",
            "llm_c_memory_add",
            "llm_c_memory_search",
        ],
    }


__all__ = [
    "is_llm_c_available",
    "llm_c_memory_add",
    "llm_c_memory_search",
    "llm_c_get_info",
]

if _LLM_C_AVAILABLE:
    _logger.info("llm.c adapter configured")
else:
    _logger.debug("llm.c adapter not configured")
