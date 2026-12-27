"""reactive-resume integration for OKTIMAS.

reactive-resume (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/reactive-resume/reactive-resume

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACTIVE_RESUME_REACTIVE_RESUME_URL',)
_REACTIVE_RESUME_REACTIVE_RESUME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACTIVE_RESUME_REACTIVE_RESUME_ENDPOINT = _val
        break
_REACTIVE_RESUME_REACTIVE_RESUME_AVAILABLE = bool(_REACTIVE_RESUME_REACTIVE_RESUME_ENDPOINT)
_REACTIVE_RESUME_REACTIVE_RESUME_IMPORT_ERROR = None if _REACTIVE_RESUME_REACTIVE_RESUME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the reactive-resume adapter"
)


_logger = logging.getLogger("oktimas.reactive_resume_reactive_resume")


def is_reactive_resume_reactive_resume_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACTIVE_RESUME_REACTIVE_RESUME_AVAILABLE


def reactive_resume_reactive_resume_memory_add(text: str, namespace: str = "reactive_resume_reactive_resume") -> str:
    """Store a note in the OKTIMAS memory layer under the reactive-resume namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reactive_resume_reactive_resume_memory_search(query: str, namespace: str = "reactive_resume_reactive_resume", k: int = 3) -> list:
    """Search OKTIMAS memory for reactive-resume notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reactive_resume_reactive_resume_get_info() -> dict:
    """Return reactive-resume integration info for discovery/registry."""
    return {
        "name": "reactive-resume",
        "repo": "https://github.com/reactive-resume/reactive-resume",
        "license": "MIT",
        "kind": "adapter",
        "available": _REACTIVE_RESUME_REACTIVE_RESUME_AVAILABLE,
        "load_error": _REACTIVE_RESUME_REACTIVE_RESUME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reactive_resume_reactive_resume_available",
            "reactive_resume_reactive_resume_memory_add",
            "reactive_resume_reactive_resume_memory_search",
        ],
    }


__all__ = [
    "is_reactive_resume_reactive_resume_available",
    "reactive_resume_reactive_resume_memory_add",
    "reactive_resume_reactive_resume_memory_search",
    "reactive_resume_reactive_resume_get_info",
]

if _REACTIVE_RESUME_REACTIVE_RESUME_AVAILABLE:
    _logger.info("reactive-resume adapter configured")
else:
    _logger.debug("reactive-resume adapter not configured")
