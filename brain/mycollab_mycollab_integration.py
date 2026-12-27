"""MyCollab/mycollab integration for OKTIMAS.

MyCollab/mycollab (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MyCollab/mycollab

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYCOLLAB_MYCOLLAB_URL',)
_MYCOLLAB_MYCOLLAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYCOLLAB_MYCOLLAB_ENDPOINT = _val
        break
_MYCOLLAB_MYCOLLAB_AVAILABLE = bool(_MYCOLLAB_MYCOLLAB_ENDPOINT)
_MYCOLLAB_MYCOLLAB_IMPORT_ERROR = None if _MYCOLLAB_MYCOLLAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MyCollab/mycollab adapter"
)


_logger = logging.getLogger("oktimas.mycollab_mycollab")


def is_mycollab_mycollab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYCOLLAB_MYCOLLAB_AVAILABLE


def mycollab_mycollab_memory_add(text: str, namespace: str = "mycollab_mycollab") -> str:
    """Store a note in the OKTIMAS memory layer under the MyCollab/mycollab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mycollab_mycollab_memory_search(query: str, namespace: str = "mycollab_mycollab", k: int = 3) -> list:
    """Search OKTIMAS memory for MyCollab/mycollab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mycollab_mycollab_get_info() -> dict:
    """Return MyCollab/mycollab integration info for discovery/registry."""
    return {
        "name": "MyCollab/mycollab",
        "repo": "https://github.com/MyCollab/mycollab",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYCOLLAB_MYCOLLAB_AVAILABLE,
        "load_error": _MYCOLLAB_MYCOLLAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mycollab_mycollab_available",
            "mycollab_mycollab_memory_add",
            "mycollab_mycollab_memory_search",
        ],
    }


__all__ = [
    "is_mycollab_mycollab_available",
    "mycollab_mycollab_memory_add",
    "mycollab_mycollab_memory_search",
    "mycollab_mycollab_get_info",
]

if _MYCOLLAB_MYCOLLAB_AVAILABLE:
    _logger.info("MyCollab/mycollab adapter configured")
else:
    _logger.debug("MyCollab/mycollab adapter not configured")
