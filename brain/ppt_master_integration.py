"""ppt-master integration for OKTIMAS.

ppt-master (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hugohe3/ppt-master

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PPT_MASTER_URL',)
_PPT_MASTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PPT_MASTER_ENDPOINT = _val
        break
_PPT_MASTER_AVAILABLE = bool(_PPT_MASTER_ENDPOINT)
_PPT_MASTER_IMPORT_ERROR = None if _PPT_MASTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ppt-master adapter"
)


_logger = logging.getLogger("oktimas.ppt_master")


def is_ppt_master_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PPT_MASTER_AVAILABLE


def ppt_master_memory_add(text: str, namespace: str = "ppt_master") -> str:
    """Store a note in the OKTIMAS memory layer under the ppt-master namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ppt_master_memory_search(query: str, namespace: str = "ppt_master", k: int = 3) -> list:
    """Search OKTIMAS memory for ppt-master notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ppt_master_get_info() -> dict:
    """Return ppt-master integration info for discovery/registry."""
    return {
        "name": "ppt-master",
        "repo": "https://github.com/hugohe3/ppt-master",
        "license": "unverified",
        "kind": "adapter",
        "available": _PPT_MASTER_AVAILABLE,
        "load_error": _PPT_MASTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ppt_master_available",
            "ppt_master_memory_add",
            "ppt_master_memory_search",
        ],
    }


__all__ = [
    "is_ppt_master_available",
    "ppt_master_memory_add",
    "ppt_master_memory_search",
    "ppt_master_get_info",
]

if _PPT_MASTER_AVAILABLE:
    _logger.info("ppt-master adapter configured")
else:
    _logger.debug("ppt-master adapter not configured")
