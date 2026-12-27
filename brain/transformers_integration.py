"""transformers integration for OKTIMAS.

transformers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/transformers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRANSFORMERS_URL',)
_TRANSFORMERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRANSFORMERS_ENDPOINT = _val
        break
_TRANSFORMERS_AVAILABLE = bool(_TRANSFORMERS_ENDPOINT)
_TRANSFORMERS_IMPORT_ERROR = None if _TRANSFORMERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the transformers adapter"
)


_logger = logging.getLogger("oktimas.transformers")


def is_transformers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRANSFORMERS_AVAILABLE


def transformers_memory_add(text: str, namespace: str = "transformers") -> str:
    """Store a note in the OKTIMAS memory layer under the transformers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def transformers_memory_search(query: str, namespace: str = "transformers", k: int = 3) -> list:
    """Search OKTIMAS memory for transformers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def transformers_get_info() -> dict:
    """Return transformers integration info for discovery/registry."""
    return {
        "name": "transformers",
        "repo": "https://github.com/huggingface/transformers",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRANSFORMERS_AVAILABLE,
        "load_error": _TRANSFORMERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_transformers_available",
            "transformers_memory_add",
            "transformers_memory_search",
        ],
    }


__all__ = [
    "is_transformers_available",
    "transformers_memory_add",
    "transformers_memory_search",
    "transformers_get_info",
]

if _TRANSFORMERS_AVAILABLE:
    _logger.info("transformers adapter configured")
else:
    _logger.debug("transformers adapter not configured")
