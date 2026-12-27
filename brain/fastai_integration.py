"""fastai integration for OKTIMAS.

fastai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fastai/fastai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FASTAI_URL',)
_FASTAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTAI_ENDPOINT = _val
        break
_FASTAI_AVAILABLE = bool(_FASTAI_ENDPOINT)
_FASTAI_IMPORT_ERROR = None if _FASTAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fastai adapter"
)


_logger = logging.getLogger("oktimas.fastai")


def is_fastai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTAI_AVAILABLE


def fastai_memory_add(text: str, namespace: str = "fastai") -> str:
    """Store a note in the OKTIMAS memory layer under the fastai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastai_memory_search(query: str, namespace: str = "fastai", k: int = 3) -> list:
    """Search OKTIMAS memory for fastai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastai_get_info() -> dict:
    """Return fastai integration info for discovery/registry."""
    return {
        "name": "fastai",
        "repo": "https://github.com/fastai/fastai",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTAI_AVAILABLE,
        "load_error": _FASTAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastai_available",
            "fastai_memory_add",
            "fastai_memory_search",
        ],
    }


__all__ = [
    "is_fastai_available",
    "fastai_memory_add",
    "fastai_memory_search",
    "fastai_get_info",
]

if _FASTAI_AVAILABLE:
    _logger.info("fastai adapter configured")
else:
    _logger.debug("fastai adapter not configured")
