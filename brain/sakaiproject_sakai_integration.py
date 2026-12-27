"""sakaiproject/sakai integration for OKTIMAS.

sakaiproject/sakai (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sakaiproject/sakai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAKAIPROJECT_SAKAI_URL',)
_SAKAIPROJECT_SAKAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAKAIPROJECT_SAKAI_ENDPOINT = _val
        break
_SAKAIPROJECT_SAKAI_AVAILABLE = bool(_SAKAIPROJECT_SAKAI_ENDPOINT)
_SAKAIPROJECT_SAKAI_IMPORT_ERROR = None if _SAKAIPROJECT_SAKAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sakaiproject/sakai adapter"
)


_logger = logging.getLogger("oktimas.sakaiproject_sakai")


def is_sakaiproject_sakai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAKAIPROJECT_SAKAI_AVAILABLE


def sakaiproject_sakai_memory_add(text: str, namespace: str = "sakaiproject_sakai") -> str:
    """Store a note in the OKTIMAS memory layer under the sakaiproject/sakai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sakaiproject_sakai_memory_search(query: str, namespace: str = "sakaiproject_sakai", k: int = 3) -> list:
    """Search OKTIMAS memory for sakaiproject/sakai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sakaiproject_sakai_get_info() -> dict:
    """Return sakaiproject/sakai integration info for discovery/registry."""
    return {
        "name": "sakaiproject/sakai",
        "repo": "https://github.com/sakaiproject/sakai",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAKAIPROJECT_SAKAI_AVAILABLE,
        "load_error": _SAKAIPROJECT_SAKAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sakaiproject_sakai_available",
            "sakaiproject_sakai_memory_add",
            "sakaiproject_sakai_memory_search",
        ],
    }


__all__ = [
    "is_sakaiproject_sakai_available",
    "sakaiproject_sakai_memory_add",
    "sakaiproject_sakai_memory_search",
    "sakaiproject_sakai_get_info",
]

if _SAKAIPROJECT_SAKAI_AVAILABLE:
    _logger.info("sakaiproject/sakai adapter configured")
else:
    _logger.debug("sakaiproject/sakai adapter not configured")
