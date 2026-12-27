"""propublica/timeline-setter integration for OKTIMAS.

propublica/timeline-setter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/propublica/timeline-setter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROPUBLICA_TIMELINE_SETTER_URL',)
_PROPUBLICA_TIMELINE_SETTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROPUBLICA_TIMELINE_SETTER_ENDPOINT = _val
        break
_PROPUBLICA_TIMELINE_SETTER_AVAILABLE = bool(_PROPUBLICA_TIMELINE_SETTER_ENDPOINT)
_PROPUBLICA_TIMELINE_SETTER_IMPORT_ERROR = None if _PROPUBLICA_TIMELINE_SETTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the propublica/timeline-setter adapter"
)


_logger = logging.getLogger("oktimas.propublica_timeline_setter")


def is_propublica_timeline_setter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROPUBLICA_TIMELINE_SETTER_AVAILABLE


def propublica_timeline_setter_memory_add(text: str, namespace: str = "propublica_timeline_setter") -> str:
    """Store a note in the OKTIMAS memory layer under the propublica/timeline-setter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def propublica_timeline_setter_memory_search(query: str, namespace: str = "propublica_timeline_setter", k: int = 3) -> list:
    """Search OKTIMAS memory for propublica/timeline-setter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def propublica_timeline_setter_get_info() -> dict:
    """Return propublica/timeline-setter integration info for discovery/registry."""
    return {
        "name": "propublica/timeline-setter",
        "repo": "https://github.com/propublica/timeline-setter",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROPUBLICA_TIMELINE_SETTER_AVAILABLE,
        "load_error": _PROPUBLICA_TIMELINE_SETTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_propublica_timeline_setter_available",
            "propublica_timeline_setter_memory_add",
            "propublica_timeline_setter_memory_search",
        ],
    }


__all__ = [
    "is_propublica_timeline_setter_available",
    "propublica_timeline_setter_memory_add",
    "propublica_timeline_setter_memory_search",
    "propublica_timeline_setter_get_info",
]

if _PROPUBLICA_TIMELINE_SETTER_AVAILABLE:
    _logger.info("propublica/timeline-setter adapter configured")
else:
    _logger.debug("propublica/timeline-setter adapter not configured")
