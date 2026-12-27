"""easy-dataset integration for OKTIMAS.

easy-dataset (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ConardLi/easy-dataset

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASY_DATASET_URL',)
_EASY_DATASET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASY_DATASET_ENDPOINT = _val
        break
_EASY_DATASET_AVAILABLE = bool(_EASY_DATASET_ENDPOINT)
_EASY_DATASET_IMPORT_ERROR = None if _EASY_DATASET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the easy-dataset adapter"
)


_logger = logging.getLogger("oktimas.easy_dataset")


def is_easy_dataset_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASY_DATASET_AVAILABLE


def easy_dataset_memory_add(text: str, namespace: str = "easy_dataset") -> str:
    """Store a note in the OKTIMAS memory layer under the easy-dataset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easy_dataset_memory_search(query: str, namespace: str = "easy_dataset", k: int = 3) -> list:
    """Search OKTIMAS memory for easy-dataset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easy_dataset_get_info() -> dict:
    """Return easy-dataset integration info for discovery/registry."""
    return {
        "name": "easy-dataset",
        "repo": "https://github.com/ConardLi/easy-dataset",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASY_DATASET_AVAILABLE,
        "load_error": _EASY_DATASET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easy_dataset_available",
            "easy_dataset_memory_add",
            "easy_dataset_memory_search",
        ],
    }


__all__ = [
    "is_easy_dataset_available",
    "easy_dataset_memory_add",
    "easy_dataset_memory_search",
    "easy_dataset_get_info",
]

if _EASY_DATASET_AVAILABLE:
    _logger.info("easy-dataset adapter configured")
else:
    _logger.debug("easy-dataset adapter not configured")
