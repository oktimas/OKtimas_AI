"""JobShopLib integration for OKTIMAS.

JobShopLib (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pabloo22/job_shop_lib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOBSHOPLIB_URL',)
_JOBSHOPLIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOBSHOPLIB_ENDPOINT = _val
        break
_JOBSHOPLIB_AVAILABLE = bool(_JOBSHOPLIB_ENDPOINT)
_JOBSHOPLIB_IMPORT_ERROR = None if _JOBSHOPLIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JobShopLib adapter"
)


_logger = logging.getLogger("oktimas.jobshoplib")


def is_jobshoplib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOBSHOPLIB_AVAILABLE


def jobshoplib_memory_add(text: str, namespace: str = "jobshoplib") -> str:
    """Store a note in the OKTIMAS memory layer under the JobShopLib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jobshoplib_memory_search(query: str, namespace: str = "jobshoplib", k: int = 3) -> list:
    """Search OKTIMAS memory for JobShopLib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jobshoplib_get_info() -> dict:
    """Return JobShopLib integration info for discovery/registry."""
    return {
        "name": "JobShopLib",
        "repo": "https://github.com/pabloo22/job_shop_lib",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOBSHOPLIB_AVAILABLE,
        "load_error": _JOBSHOPLIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jobshoplib_available",
            "jobshoplib_memory_add",
            "jobshoplib_memory_search",
        ],
    }


__all__ = [
    "is_jobshoplib_available",
    "jobshoplib_memory_add",
    "jobshoplib_memory_search",
    "jobshoplib_get_info",
]

if _JOBSHOPLIB_AVAILABLE:
    _logger.info("JobShopLib adapter configured")
else:
    _logger.debug("JobShopLib adapter not configured")
