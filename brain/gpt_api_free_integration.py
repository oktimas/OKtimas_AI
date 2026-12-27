"""GPT_API_free integration for OKTIMAS.

GPT_API_free (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatanywhere/gpt_api_free

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPT_API_FREE_URL',)
_GPT_API_FREE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_API_FREE_ENDPOINT = _val
        break
_GPT_API_FREE_AVAILABLE = bool(_GPT_API_FREE_ENDPOINT)
_GPT_API_FREE_IMPORT_ERROR = None if _GPT_API_FREE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPT_API_free adapter"
)


_logger = logging.getLogger("oktimas.gpt_api_free")


def is_gpt_api_free_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_API_FREE_AVAILABLE


def gpt_api_free_memory_add(text: str, namespace: str = "gpt_api_free") -> str:
    """Store a note in the OKTIMAS memory layer under the GPT_API_free namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_api_free_memory_search(query: str, namespace: str = "gpt_api_free", k: int = 3) -> list:
    """Search OKTIMAS memory for GPT_API_free notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_api_free_get_info() -> dict:
    """Return GPT_API_free integration info for discovery/registry."""
    return {
        "name": "GPT_API_free",
        "repo": "https://github.com/chatanywhere/gpt_api_free",
        "license": "unverified",
        "kind": "adapter",
        "available": _GPT_API_FREE_AVAILABLE,
        "load_error": _GPT_API_FREE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_api_free_available",
            "gpt_api_free_memory_add",
            "gpt_api_free_memory_search",
        ],
    }


__all__ = [
    "is_gpt_api_free_available",
    "gpt_api_free_memory_add",
    "gpt_api_free_memory_search",
    "gpt_api_free_get_info",
]

if _GPT_API_FREE_AVAILABLE:
    _logger.info("GPT_API_free adapter configured")
else:
    _logger.debug("GPT_API_free adapter not configured")
