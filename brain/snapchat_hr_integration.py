"""Snapchat HR integration for OKTIMAS.

Snapchat HR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snapchat/snapchat-hr-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SNAPCHAT_HR_URL',)
_SNAPCHAT_HR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SNAPCHAT_HR_ENDPOINT = _val
        break
_SNAPCHAT_HR_AVAILABLE = bool(_SNAPCHAT_HR_ENDPOINT)
_SNAPCHAT_HR_IMPORT_ERROR = None if _SNAPCHAT_HR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Snapchat HR adapter"
)


_logger = logging.getLogger("oktimas.snapchat_hr")


def is_snapchat_hr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SNAPCHAT_HR_AVAILABLE


def snapchat_hr_memory_add(text: str, namespace: str = "snapchat_hr") -> str:
    """Store a note in the OKTIMAS memory layer under the Snapchat HR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def snapchat_hr_memory_search(query: str, namespace: str = "snapchat_hr", k: int = 3) -> list:
    """Search OKTIMAS memory for Snapchat HR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def snapchat_hr_get_info() -> dict:
    """Return Snapchat HR integration info for discovery/registry."""
    return {
        "name": "Snapchat HR",
        "repo": "https://github.com/snapchat/snapchat-hr-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SNAPCHAT_HR_AVAILABLE,
        "load_error": _SNAPCHAT_HR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_snapchat_hr_available",
            "snapchat_hr_memory_add",
            "snapchat_hr_memory_search",
        ],
    }


__all__ = [
    "is_snapchat_hr_available",
    "snapchat_hr_memory_add",
    "snapchat_hr_memory_search",
    "snapchat_hr_get_info",
]

if _SNAPCHAT_HR_AVAILABLE:
    _logger.info("Snapchat HR adapter configured")
else:
    _logger.debug("Snapchat HR adapter not configured")
