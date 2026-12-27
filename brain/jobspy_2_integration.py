"""JobSpy integration for OKTIMAS.

JobSpy (unverified) [1342] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/speedyapply/JobSpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JOBSPY_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOBSPY_2_ENDPOINT = _val
        break
_JOBSPY_2_AVAILABLE = bool(_JOBSPY_2_ENDPOINT)
_JOBSPY_2_IMPORT_ERROR = None if _JOBSPY_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JobSpy adapter"
)


_logger = logging.getLogger("oktimas.jobspy_2")


def is_jobspy_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOBSPY_2_AVAILABLE


def jobspy_2_memory_add(text: str, namespace: str = "jobspy_2") -> str:
    """Store a note in the OKTIMAS memory layer under the JobSpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jobspy_2_memory_search(query: str, namespace: str = "jobspy_2", k: int = 3) -> list:
    """Search OKTIMAS memory for JobSpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jobspy_2_get_info() -> dict:
    """Return JobSpy integration info for discovery/registry."""
    return {
        "name": "JobSpy",
        "repo": "https://github.com/speedyapply/JobSpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOBSPY_2_AVAILABLE,
        "load_error": _JOBSPY_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jobspy_2_available",
            "jobspy_2_memory_add",
            "jobspy_2_memory_search",
        ],
    }


__all__ = [
    "is_jobspy_2_available",
    "jobspy_2_memory_add",
    "jobspy_2_memory_search",
    "jobspy_2_get_info",
]

if _JOBSPY_2_AVAILABLE:
    _logger.info("JobSpy adapter configured")
else:
    _logger.debug("JobSpy adapter not configured")
