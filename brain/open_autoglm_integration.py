"""Open-AutoGLM integration for OKTIMAS.

Open-AutoGLM (unverified) [19] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/Open-AutoGLM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_AUTOGLM_URL',)
_OPEN_AUTOGLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_AUTOGLM_ENDPOINT = _val
        break
_OPEN_AUTOGLM_AVAILABLE = bool(_OPEN_AUTOGLM_ENDPOINT)
_OPEN_AUTOGLM_IMPORT_ERROR = None if _OPEN_AUTOGLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-AutoGLM adapter"
)


_logger = logging.getLogger("oktimas.open_autoglm")


def is_open_autoglm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_AUTOGLM_AVAILABLE


def open_autoglm_memory_add(text: str, namespace: str = "open_autoglm") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-AutoGLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_autoglm_memory_search(query: str, namespace: str = "open_autoglm", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-AutoGLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_autoglm_get_info() -> dict:
    """Return Open-AutoGLM integration info for discovery/registry."""
    return {
        "name": "Open-AutoGLM",
        "repo": "https://github.com/zai-org/Open-AutoGLM",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_AUTOGLM_AVAILABLE,
        "load_error": _OPEN_AUTOGLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_autoglm_available",
            "open_autoglm_memory_add",
            "open_autoglm_memory_search",
        ],
    }


__all__ = [
    "is_open_autoglm_available",
    "open_autoglm_memory_add",
    "open_autoglm_memory_search",
    "open_autoglm_get_info",
]

if _OPEN_AUTOGLM_AVAILABLE:
    _logger.info("Open-AutoGLM adapter configured")
else:
    _logger.debug("Open-AutoGLM adapter not configured")
