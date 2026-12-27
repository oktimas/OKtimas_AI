"""vellum-assistant integration for OKTIMAS.

vellum-assistant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vellum-ai/vellum-assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VELLUM_ASSISTANT_URL',)
_VELLUM_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VELLUM_ASSISTANT_ENDPOINT = _val
        break
_VELLUM_ASSISTANT_AVAILABLE = bool(_VELLUM_ASSISTANT_ENDPOINT)
_VELLUM_ASSISTANT_IMPORT_ERROR = None if _VELLUM_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vellum-assistant adapter"
)


_logger = logging.getLogger("oktimas.vellum_assistant")


def is_vellum_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VELLUM_ASSISTANT_AVAILABLE


def vellum_assistant_memory_add(text: str, namespace: str = "vellum_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the vellum-assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vellum_assistant_memory_search(query: str, namespace: str = "vellum_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for vellum-assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vellum_assistant_get_info() -> dict:
    """Return vellum-assistant integration info for discovery/registry."""
    return {
        "name": "vellum-assistant",
        "repo": "https://github.com/vellum-ai/vellum-assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _VELLUM_ASSISTANT_AVAILABLE,
        "load_error": _VELLUM_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vellum_assistant_available",
            "vellum_assistant_memory_add",
            "vellum_assistant_memory_search",
        ],
    }


__all__ = [
    "is_vellum_assistant_available",
    "vellum_assistant_memory_add",
    "vellum_assistant_memory_search",
    "vellum_assistant_get_info",
]

if _VELLUM_ASSISTANT_AVAILABLE:
    _logger.info("vellum-assistant adapter configured")
else:
    _logger.debug("vellum-assistant adapter not configured")
