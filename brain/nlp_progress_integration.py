"""NLP-progress integration for OKTIMAS.

NLP-progress (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sebastianruder/NLP-progress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NLP_PROGRESS_URL',)
_NLP_PROGRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NLP_PROGRESS_ENDPOINT = _val
        break
_NLP_PROGRESS_AVAILABLE = bool(_NLP_PROGRESS_ENDPOINT)
_NLP_PROGRESS_IMPORT_ERROR = None if _NLP_PROGRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NLP-progress adapter"
)


_logger = logging.getLogger("oktimas.nlp_progress")


def is_nlp_progress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NLP_PROGRESS_AVAILABLE


def nlp_progress_memory_add(text: str, namespace: str = "nlp_progress") -> str:
    """Store a note in the OKTIMAS memory layer under the NLP-progress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nlp_progress_memory_search(query: str, namespace: str = "nlp_progress", k: int = 3) -> list:
    """Search OKTIMAS memory for NLP-progress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nlp_progress_get_info() -> dict:
    """Return NLP-progress integration info for discovery/registry."""
    return {
        "name": "NLP-progress",
        "repo": "https://github.com/sebastianruder/NLP-progress",
        "license": "unverified",
        "kind": "adapter",
        "available": _NLP_PROGRESS_AVAILABLE,
        "load_error": _NLP_PROGRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nlp_progress_available",
            "nlp_progress_memory_add",
            "nlp_progress_memory_search",
        ],
    }


__all__ = [
    "is_nlp_progress_available",
    "nlp_progress_memory_add",
    "nlp_progress_memory_search",
    "nlp_progress_get_info",
]

if _NLP_PROGRESS_AVAILABLE:
    _logger.info("NLP-progress adapter configured")
else:
    _logger.debug("NLP-progress adapter not configured")
