"""LLaMA-Omni integration for OKTIMAS.

LLaMA-Omni (unverified) [201] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ictnlp/LLaMA-Omni

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLAMA_OMNI_URL',)
_LLAMA_OMNI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLAMA_OMNI_ENDPOINT = _val
        break
_LLAMA_OMNI_AVAILABLE = bool(_LLAMA_OMNI_ENDPOINT)
_LLAMA_OMNI_IMPORT_ERROR = None if _LLAMA_OMNI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LLaMA-Omni adapter"
)


_logger = logging.getLogger("oktimas.llama_omni")


def is_llama_omni_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLAMA_OMNI_AVAILABLE


def llama_omni_memory_add(text: str, namespace: str = "llama_omni") -> str:
    """Store a note in the OKTIMAS memory layer under the LLaMA-Omni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_omni_memory_search(query: str, namespace: str = "llama_omni", k: int = 3) -> list:
    """Search OKTIMAS memory for LLaMA-Omni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_omni_get_info() -> dict:
    """Return LLaMA-Omni integration info for discovery/registry."""
    return {
        "name": "LLaMA-Omni",
        "repo": "https://github.com/ictnlp/LLaMA-Omni",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLAMA_OMNI_AVAILABLE,
        "load_error": _LLAMA_OMNI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llama_omni_available",
            "llama_omni_memory_add",
            "llama_omni_memory_search",
        ],
    }


__all__ = [
    "is_llama_omni_available",
    "llama_omni_memory_add",
    "llama_omni_memory_search",
    "llama_omni_get_info",
]

if _LLAMA_OMNI_AVAILABLE:
    _logger.info("LLaMA-Omni adapter configured")
else:
    _logger.debug("LLaMA-Omni adapter not configured")
