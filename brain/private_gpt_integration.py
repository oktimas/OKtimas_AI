"""PrivateGPT integration for OKTIMAS.

PrivateGPT (Apache-2.0) [B257] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zylon-ai/private-gpt

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRIVATE_GPT_URL',)
_PRIVATE_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRIVATE_GPT_ENDPOINT = _val
        break
_PRIVATE_GPT_AVAILABLE = bool(_PRIVATE_GPT_ENDPOINT)
_PRIVATE_GPT_IMPORT_ERROR = None if _PRIVATE_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PrivateGPT adapter"
)


_logger = logging.getLogger("oktimas.private_gpt")


def is_private_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRIVATE_GPT_AVAILABLE


def private_gpt_memory_add(text: str, namespace: str = "private_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the PrivateGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def private_gpt_memory_search(query: str, namespace: str = "private_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for PrivateGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def private_gpt_get_info() -> dict:
    """Return PrivateGPT integration info for discovery/registry."""
    return {
        "name": "PrivateGPT",
        "repo": "https://github.com/zylon-ai/private-gpt",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PRIVATE_GPT_AVAILABLE,
        "load_error": _PRIVATE_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_private_gpt_available",
            "private_gpt_memory_add",
            "private_gpt_memory_search",
        ],
    }


__all__ = [
    "is_private_gpt_available",
    "private_gpt_memory_add",
    "private_gpt_memory_search",
    "private_gpt_get_info",
]

if _PRIVATE_GPT_AVAILABLE:
    _logger.info("PrivateGPT adapter configured")
else:
    _logger.debug("PrivateGPT adapter not configured")
