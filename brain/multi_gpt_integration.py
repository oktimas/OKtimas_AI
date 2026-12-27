"""Multi GPT integration for OKTIMAS.

Multi GPT (MIT) [68] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sidhq/Multi-GPT

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MULTI_GPT_URL',)
_MULTI_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MULTI_GPT_ENDPOINT = _val
        break
_MULTI_GPT_AVAILABLE = bool(_MULTI_GPT_ENDPOINT)
_MULTI_GPT_IMPORT_ERROR = None if _MULTI_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Multi GPT adapter"
)


_logger = logging.getLogger("oktimas.multi_gpt")


def is_multi_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MULTI_GPT_AVAILABLE


def multi_gpt_memory_add(text: str, namespace: str = "multi_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the Multi GPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def multi_gpt_memory_search(query: str, namespace: str = "multi_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for Multi GPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def multi_gpt_get_info() -> dict:
    """Return Multi GPT integration info for discovery/registry."""
    return {
        "name": "Multi GPT",
        "repo": "https://github.com/sidhq/Multi-GPT",
        "license": "MIT",
        "kind": "adapter",
        "available": _MULTI_GPT_AVAILABLE,
        "load_error": _MULTI_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_multi_gpt_available",
            "multi_gpt_memory_add",
            "multi_gpt_memory_search",
        ],
    }


__all__ = [
    "is_multi_gpt_available",
    "multi_gpt_memory_add",
    "multi_gpt_memory_search",
    "multi_gpt_get_info",
]

if _MULTI_GPT_AVAILABLE:
    _logger.info("Multi GPT adapter configured")
else:
    _logger.debug("Multi GPT adapter not configured")
