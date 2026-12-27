"""img2dataset integration for OKTIMAS.

img2dataset (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rom1504/img2dataset

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IMG2DATASET_URL',)
_IMG2DATASET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IMG2DATASET_ENDPOINT = _val
        break
_IMG2DATASET_AVAILABLE = bool(_IMG2DATASET_ENDPOINT)
_IMG2DATASET_IMPORT_ERROR = None if _IMG2DATASET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the img2dataset adapter"
)


_logger = logging.getLogger("oktimas.img2dataset")


def is_img2dataset_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IMG2DATASET_AVAILABLE


def img2dataset_memory_add(text: str, namespace: str = "img2dataset") -> str:
    """Store a note in the OKTIMAS memory layer under the img2dataset namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def img2dataset_memory_search(query: str, namespace: str = "img2dataset", k: int = 3) -> list:
    """Search OKTIMAS memory for img2dataset notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def img2dataset_get_info() -> dict:
    """Return img2dataset integration info for discovery/registry."""
    return {
        "name": "img2dataset",
        "repo": "https://github.com/rom1504/img2dataset",
        "license": "unverified",
        "kind": "adapter",
        "available": _IMG2DATASET_AVAILABLE,
        "load_error": _IMG2DATASET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_img2dataset_available",
            "img2dataset_memory_add",
            "img2dataset_memory_search",
        ],
    }


__all__ = [
    "is_img2dataset_available",
    "img2dataset_memory_add",
    "img2dataset_memory_search",
    "img2dataset_get_info",
]

if _IMG2DATASET_AVAILABLE:
    _logger.info("img2dataset adapter configured")
else:
    _logger.debug("img2dataset adapter not configured")
