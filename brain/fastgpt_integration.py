"""FastGPT integration for OKTIMAS.

FastGPT (unverified) [308] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/labring/FastGPT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FASTGPT_URL',)
_FASTGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTGPT_ENDPOINT = _val
        break
_FASTGPT_AVAILABLE = bool(_FASTGPT_ENDPOINT)
_FASTGPT_IMPORT_ERROR = None if _FASTGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FastGPT adapter"
)


_logger = logging.getLogger("oktimas.fastgpt")


def is_fastgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTGPT_AVAILABLE


def fastgpt_memory_add(text: str, namespace: str = "fastgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the FastGPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastgpt_memory_search(query: str, namespace: str = "fastgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for FastGPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastgpt_get_info() -> dict:
    """Return FastGPT integration info for discovery/registry."""
    return {
        "name": "FastGPT",
        "repo": "https://github.com/labring/FastGPT",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTGPT_AVAILABLE,
        "load_error": _FASTGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastgpt_available",
            "fastgpt_memory_add",
            "fastgpt_memory_search",
        ],
    }


__all__ = [
    "is_fastgpt_available",
    "fastgpt_memory_add",
    "fastgpt_memory_search",
    "fastgpt_get_info",
]

if _FASTGPT_AVAILABLE:
    _logger.info("FastGPT adapter configured")
else:
    _logger.debug("FastGPT adapter not configured")
