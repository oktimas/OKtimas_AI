"""OpenSpec integration for OKTIMAS.

OpenSpec (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fission-ai/openspec

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FISSION_AI_OPENSPEC_URL',)
_FISSION_AI_OPENSPEC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FISSION_AI_OPENSPEC_ENDPOINT = _val
        break
_FISSION_AI_OPENSPEC_AVAILABLE = bool(_FISSION_AI_OPENSPEC_ENDPOINT)
_FISSION_AI_OPENSPEC_IMPORT_ERROR = None if _FISSION_AI_OPENSPEC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSpec adapter"
)


_logger = logging.getLogger("oktimas.fission_ai_openspec")


def is_fission_ai_openspec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FISSION_AI_OPENSPEC_AVAILABLE


def fission_ai_openspec_memory_add(text: str, namespace: str = "fission_ai_openspec") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSpec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fission_ai_openspec_memory_search(query: str, namespace: str = "fission_ai_openspec", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSpec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fission_ai_openspec_get_info() -> dict:
    """Return OpenSpec integration info for discovery/registry."""
    return {
        "name": "OpenSpec",
        "repo": "https://github.com/fission-ai/openspec",
        "license": "MIT",
        "kind": "adapter",
        "available": _FISSION_AI_OPENSPEC_AVAILABLE,
        "load_error": _FISSION_AI_OPENSPEC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fission_ai_openspec_available",
            "fission_ai_openspec_memory_add",
            "fission_ai_openspec_memory_search",
        ],
    }


__all__ = [
    "is_fission_ai_openspec_available",
    "fission_ai_openspec_memory_add",
    "fission_ai_openspec_memory_search",
    "fission_ai_openspec_get_info",
]

if _FISSION_AI_OPENSPEC_AVAILABLE:
    _logger.info("OpenSpec adapter configured")
else:
    _logger.debug("OpenSpec adapter not configured")
