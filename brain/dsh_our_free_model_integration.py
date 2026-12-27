"""dsh-our-free-model integration for OKTIMAS.

dsh-our-free-model (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ebony-vinyl/dsh-our-free-model

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSH_OUR_FREE_MODEL_URL',)
_DSH_OUR_FREE_MODEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSH_OUR_FREE_MODEL_ENDPOINT = _val
        break
_DSH_OUR_FREE_MODEL_AVAILABLE = bool(_DSH_OUR_FREE_MODEL_ENDPOINT)
_DSH_OUR_FREE_MODEL_IMPORT_ERROR = None if _DSH_OUR_FREE_MODEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dsh-our-free-model adapter"
)


_logger = logging.getLogger("oktimas.dsh_our_free_model")


def is_dsh_our_free_model_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSH_OUR_FREE_MODEL_AVAILABLE


def dsh_our_free_model_memory_add(text: str, namespace: str = "dsh_our_free_model") -> str:
    """Store a note in the OKTIMAS memory layer under the dsh-our-free-model namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsh_our_free_model_memory_search(query: str, namespace: str = "dsh_our_free_model", k: int = 3) -> list:
    """Search OKTIMAS memory for dsh-our-free-model notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsh_our_free_model_get_info() -> dict:
    """Return dsh-our-free-model integration info for discovery/registry."""
    return {
        "name": "dsh-our-free-model",
        "repo": "https://github.com/ebony-vinyl/dsh-our-free-model",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSH_OUR_FREE_MODEL_AVAILABLE,
        "load_error": _DSH_OUR_FREE_MODEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsh_our_free_model_available",
            "dsh_our_free_model_memory_add",
            "dsh_our_free_model_memory_search",
        ],
    }


__all__ = [
    "is_dsh_our_free_model_available",
    "dsh_our_free_model_memory_add",
    "dsh_our_free_model_memory_search",
    "dsh_our_free_model_get_info",
]

if _DSH_OUR_FREE_MODEL_AVAILABLE:
    _logger.info("dsh-our-free-model adapter configured")
else:
    _logger.debug("dsh-our-free-model adapter not configured")
