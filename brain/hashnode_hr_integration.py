"""Hashnode HR integration for OKTIMAS.

Hashnode HR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashnode/hashnode-hr-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASHNODE_HR_URL',)
_HASHNODE_HR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HASHNODE_HR_ENDPOINT = _val
        break
_HASHNODE_HR_AVAILABLE = bool(_HASHNODE_HR_ENDPOINT)
_HASHNODE_HR_IMPORT_ERROR = None if _HASHNODE_HR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hashnode HR adapter"
)


_logger = logging.getLogger("oktimas.hashnode_hr")


def is_hashnode_hr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HASHNODE_HR_AVAILABLE


def hashnode_hr_memory_add(text: str, namespace: str = "hashnode_hr") -> str:
    """Store a note in the OKTIMAS memory layer under the Hashnode HR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hashnode_hr_memory_search(query: str, namespace: str = "hashnode_hr", k: int = 3) -> list:
    """Search OKTIMAS memory for Hashnode HR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hashnode_hr_get_info() -> dict:
    """Return Hashnode HR integration info for discovery/registry."""
    return {
        "name": "Hashnode HR",
        "repo": "https://github.com/hashnode/hashnode-hr-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _HASHNODE_HR_AVAILABLE,
        "load_error": _HASHNODE_HR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hashnode_hr_available",
            "hashnode_hr_memory_add",
            "hashnode_hr_memory_search",
        ],
    }


__all__ = [
    "is_hashnode_hr_available",
    "hashnode_hr_memory_add",
    "hashnode_hr_memory_search",
    "hashnode_hr_get_info",
]

if _HASHNODE_HR_AVAILABLE:
    _logger.info("Hashnode HR adapter configured")
else:
    _logger.debug("Hashnode HR adapter not configured")
