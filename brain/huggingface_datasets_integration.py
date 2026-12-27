"""datasets integration for OKTIMAS.

datasets (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/datasets

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUGGINGFACE_DATASETS_URL',)
_HUGGINGFACE_DATASETS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUGGINGFACE_DATASETS_ENDPOINT = _val
        break
_HUGGINGFACE_DATASETS_AVAILABLE = bool(_HUGGINGFACE_DATASETS_ENDPOINT)
_HUGGINGFACE_DATASETS_IMPORT_ERROR = None if _HUGGINGFACE_DATASETS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the datasets adapter"
)


_logger = logging.getLogger("oktimas.huggingface_datasets")


def is_huggingface_datasets_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUGGINGFACE_DATASETS_AVAILABLE


def huggingface_datasets_memory_add(text: str, namespace: str = "huggingface_datasets") -> str:
    """Store a note in the OKTIMAS memory layer under the datasets namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def huggingface_datasets_memory_search(query: str, namespace: str = "huggingface_datasets", k: int = 3) -> list:
    """Search OKTIMAS memory for datasets notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def huggingface_datasets_get_info() -> dict:
    """Return datasets integration info for discovery/registry."""
    return {
        "name": "datasets",
        "repo": "https://github.com/huggingface/datasets",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HUGGINGFACE_DATASETS_AVAILABLE,
        "load_error": _HUGGINGFACE_DATASETS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_huggingface_datasets_available",
            "huggingface_datasets_memory_add",
            "huggingface_datasets_memory_search",
        ],
    }


__all__ = [
    "is_huggingface_datasets_available",
    "huggingface_datasets_memory_add",
    "huggingface_datasets_memory_search",
    "huggingface_datasets_get_info",
]

if _HUGGINGFACE_DATASETS_AVAILABLE:
    _logger.info("datasets adapter configured")
else:
    _logger.debug("datasets adapter not configured")
