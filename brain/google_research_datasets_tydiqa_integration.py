"""google-research-datasets/tydiqa integration for OKTIMAS.

google-research-datasets/tydiqa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google-research-datasets/tydiqa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_RESEARCH_DATASETS_TYDIQA_URL',)
_GOOGLE_RESEARCH_DATASETS_TYDIQA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_RESEARCH_DATASETS_TYDIQA_ENDPOINT = _val
        break
_GOOGLE_RESEARCH_DATASETS_TYDIQA_AVAILABLE = bool(_GOOGLE_RESEARCH_DATASETS_TYDIQA_ENDPOINT)
_GOOGLE_RESEARCH_DATASETS_TYDIQA_IMPORT_ERROR = None if _GOOGLE_RESEARCH_DATASETS_TYDIQA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the google-research-datasets/tydiqa adapter"
)


_logger = logging.getLogger("oktimas.google_research_datasets_tydiqa")


def is_google_research_datasets_tydiqa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_RESEARCH_DATASETS_TYDIQA_AVAILABLE


def google_research_datasets_tydiqa_memory_add(text: str, namespace: str = "google_research_datasets_tydiqa") -> str:
    """Store a note in the OKTIMAS memory layer under the google-research-datasets/tydiqa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_research_datasets_tydiqa_memory_search(query: str, namespace: str = "google_research_datasets_tydiqa", k: int = 3) -> list:
    """Search OKTIMAS memory for google-research-datasets/tydiqa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_research_datasets_tydiqa_get_info() -> dict:
    """Return google-research-datasets/tydiqa integration info for discovery/registry."""
    return {
        "name": "google-research-datasets/tydiqa",
        "repo": "https://github.com/google-research-datasets/tydiqa",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOOGLE_RESEARCH_DATASETS_TYDIQA_AVAILABLE,
        "load_error": _GOOGLE_RESEARCH_DATASETS_TYDIQA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_research_datasets_tydiqa_available",
            "google_research_datasets_tydiqa_memory_add",
            "google_research_datasets_tydiqa_memory_search",
        ],
    }


__all__ = [
    "is_google_research_datasets_tydiqa_available",
    "google_research_datasets_tydiqa_memory_add",
    "google_research_datasets_tydiqa_memory_search",
    "google_research_datasets_tydiqa_get_info",
]

if _GOOGLE_RESEARCH_DATASETS_TYDIQA_AVAILABLE:
    _logger.info("google-research-datasets/tydiqa adapter configured")
else:
    _logger.debug("google-research-datasets/tydiqa adapter not configured")
