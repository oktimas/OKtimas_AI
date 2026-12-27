"""diffusers integration for OKTIMAS.

diffusers (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/diffusers

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUGGINGFACE_DIFFUSERS_URL',)
_HUGGINGFACE_DIFFUSERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUGGINGFACE_DIFFUSERS_ENDPOINT = _val
        break
_HUGGINGFACE_DIFFUSERS_AVAILABLE = bool(_HUGGINGFACE_DIFFUSERS_ENDPOINT)
_HUGGINGFACE_DIFFUSERS_IMPORT_ERROR = None if _HUGGINGFACE_DIFFUSERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the diffusers adapter"
)


_logger = logging.getLogger("oktimas.huggingface_diffusers")


def is_huggingface_diffusers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUGGINGFACE_DIFFUSERS_AVAILABLE


def huggingface_diffusers_memory_add(text: str, namespace: str = "huggingface_diffusers") -> str:
    """Store a note in the OKTIMAS memory layer under the diffusers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def huggingface_diffusers_memory_search(query: str, namespace: str = "huggingface_diffusers", k: int = 3) -> list:
    """Search OKTIMAS memory for diffusers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def huggingface_diffusers_get_info() -> dict:
    """Return diffusers integration info for discovery/registry."""
    return {
        "name": "diffusers",
        "repo": "https://github.com/huggingface/diffusers",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HUGGINGFACE_DIFFUSERS_AVAILABLE,
        "load_error": _HUGGINGFACE_DIFFUSERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_huggingface_diffusers_available",
            "huggingface_diffusers_memory_add",
            "huggingface_diffusers_memory_search",
        ],
    }


__all__ = [
    "is_huggingface_diffusers_available",
    "huggingface_diffusers_memory_add",
    "huggingface_diffusers_memory_search",
    "huggingface_diffusers_get_info",
]

if _HUGGINGFACE_DIFFUSERS_AVAILABLE:
    _logger.info("diffusers adapter configured")
else:
    _logger.debug("diffusers adapter not configured")
