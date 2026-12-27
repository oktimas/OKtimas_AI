"""DeepResearch integration for OKTIMAS.

DeepResearch (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Alibaba-NLP/DeepResearch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPRESEARCH_URL',)
_DEEPRESEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPRESEARCH_ENDPOINT = _val
        break
_DEEPRESEARCH_AVAILABLE = bool(_DEEPRESEARCH_ENDPOINT)
_DEEPRESEARCH_IMPORT_ERROR = None if _DEEPRESEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepResearch adapter"
)


_logger = logging.getLogger("oktimas.deepresearch")


def is_deepresearch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPRESEARCH_AVAILABLE


def deepresearch_memory_add(text: str, namespace: str = "deepresearch") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepResearch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepresearch_memory_search(query: str, namespace: str = "deepresearch", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepResearch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepresearch_get_info() -> dict:
    """Return DeepResearch integration info for discovery/registry."""
    return {
        "name": "DeepResearch",
        "repo": "https://github.com/Alibaba-NLP/DeepResearch",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPRESEARCH_AVAILABLE,
        "load_error": _DEEPRESEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepresearch_available",
            "deepresearch_memory_add",
            "deepresearch_memory_search",
        ],
    }


__all__ = [
    "is_deepresearch_available",
    "deepresearch_memory_add",
    "deepresearch_memory_search",
    "deepresearch_get_info",
]

if _DEEPRESEARCH_AVAILABLE:
    _logger.info("DeepResearch adapter configured")
else:
    _logger.debug("DeepResearch adapter not configured")
