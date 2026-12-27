"""Tracee integration for OKTIMAS.

Tracee (unverified) [280] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aquasecurity/tracee

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRACEE_URL',)
_TRACEE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRACEE_ENDPOINT = _val
        break
_TRACEE_AVAILABLE = bool(_TRACEE_ENDPOINT)
_TRACEE_IMPORT_ERROR = None if _TRACEE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tracee adapter"
)


_logger = logging.getLogger("oktimas.tracee")


def is_tracee_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRACEE_AVAILABLE


def tracee_memory_add(text: str, namespace: str = "tracee") -> str:
    """Store a note in the OKTIMAS memory layer under the Tracee namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tracee_memory_search(query: str, namespace: str = "tracee", k: int = 3) -> list:
    """Search OKTIMAS memory for Tracee notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tracee_get_info() -> dict:
    """Return Tracee integration info for discovery/registry."""
    return {
        "name": "Tracee",
        "repo": "https://github.com/aquasecurity/tracee",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRACEE_AVAILABLE,
        "load_error": _TRACEE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tracee_available",
            "tracee_memory_add",
            "tracee_memory_search",
        ],
    }


__all__ = [
    "is_tracee_available",
    "tracee_memory_add",
    "tracee_memory_search",
    "tracee_get_info",
]

if _TRACEE_AVAILABLE:
    _logger.info("Tracee adapter configured")
else:
    _logger.debug("Tracee adapter not configured")
