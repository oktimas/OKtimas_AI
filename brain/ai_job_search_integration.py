"""ai-job-search integration for OKTIMAS.

ai-job-search (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ai-job-search-dev/ai-job-search

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_JOB_SEARCH_URL',)
_AI_JOB_SEARCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_JOB_SEARCH_ENDPOINT = _val
        break
_AI_JOB_SEARCH_AVAILABLE = bool(_AI_JOB_SEARCH_ENDPOINT)
_AI_JOB_SEARCH_IMPORT_ERROR = None if _AI_JOB_SEARCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-job-search adapter"
)


_logger = logging.getLogger("oktimas.ai_job_search")


def is_ai_job_search_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_JOB_SEARCH_AVAILABLE


def ai_job_search_memory_add(text: str, namespace: str = "ai_job_search") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-job-search namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_job_search_memory_search(query: str, namespace: str = "ai_job_search", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-job-search notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_job_search_get_info() -> dict:
    """Return ai-job-search integration info for discovery/registry."""
    return {
        "name": "ai-job-search",
        "repo": "https://github.com/ai-job-search-dev/ai-job-search",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_JOB_SEARCH_AVAILABLE,
        "load_error": _AI_JOB_SEARCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_job_search_available",
            "ai_job_search_memory_add",
            "ai_job_search_memory_search",
        ],
    }


__all__ = [
    "is_ai_job_search_available",
    "ai_job_search_memory_add",
    "ai_job_search_memory_search",
    "ai_job_search_get_info",
]

if _AI_JOB_SEARCH_AVAILABLE:
    _logger.info("ai-job-search adapter configured")
else:
    _logger.debug("ai-job-search adapter not configured")
