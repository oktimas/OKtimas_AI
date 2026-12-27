"""Substack HR integration for OKTIMAS.

Substack HR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/substack/substack-hr-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_HR_URL',)
_SUBSTACK_HR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_HR_ENDPOINT = _val
        break
_SUBSTACK_HR_AVAILABLE = bool(_SUBSTACK_HR_ENDPOINT)
_SUBSTACK_HR_IMPORT_ERROR = None if _SUBSTACK_HR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack HR adapter"
)


_logger = logging.getLogger("oktimas.substack_hr")


def is_substack_hr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_HR_AVAILABLE


def substack_hr_memory_add(text: str, namespace: str = "substack_hr") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack HR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_hr_memory_search(query: str, namespace: str = "substack_hr", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack HR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_hr_get_info() -> dict:
    """Return Substack HR integration info for discovery/registry."""
    return {
        "name": "Substack HR",
        "repo": "https://github.com/substack/substack-hr-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_HR_AVAILABLE,
        "load_error": _SUBSTACK_HR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_hr_available",
            "substack_hr_memory_add",
            "substack_hr_memory_search",
        ],
    }


__all__ = [
    "is_substack_hr_available",
    "substack_hr_memory_add",
    "substack_hr_memory_search",
    "substack_hr_get_info",
]

if _SUBSTACK_HR_AVAILABLE:
    _logger.info("Substack HR adapter configured")
else:
    _logger.debug("Substack HR adapter not configured")
