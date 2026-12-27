"""get_jobs integration for OKTIMAS.

get_jobs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/loks666/get_jobs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GET_JOBS_URL',)
_GET_JOBS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GET_JOBS_ENDPOINT = _val
        break
_GET_JOBS_AVAILABLE = bool(_GET_JOBS_ENDPOINT)
_GET_JOBS_IMPORT_ERROR = None if _GET_JOBS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the get_jobs adapter"
)


_logger = logging.getLogger("oktimas.get_jobs")


def is_get_jobs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GET_JOBS_AVAILABLE


def get_jobs_memory_add(text: str, namespace: str = "get_jobs") -> str:
    """Store a note in the OKTIMAS memory layer under the get_jobs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def get_jobs_memory_search(query: str, namespace: str = "get_jobs", k: int = 3) -> list:
    """Search OKTIMAS memory for get_jobs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def get_jobs_get_info() -> dict:
    """Return get_jobs integration info for discovery/registry."""
    return {
        "name": "get_jobs",
        "repo": "https://github.com/loks666/get_jobs",
        "license": "unverified",
        "kind": "adapter",
        "available": _GET_JOBS_AVAILABLE,
        "load_error": _GET_JOBS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_get_jobs_available",
            "get_jobs_memory_add",
            "get_jobs_memory_search",
        ],
    }


__all__ = [
    "is_get_jobs_available",
    "get_jobs_memory_add",
    "get_jobs_memory_search",
    "get_jobs_get_info",
]

if _GET_JOBS_AVAILABLE:
    _logger.info("get_jobs adapter configured")
else:
    _logger.debug("get_jobs adapter not configured")
