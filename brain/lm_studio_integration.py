"""LM Studio integration for OKTIMAS.

LM Studio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lmstudio-ai/lmstudio.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LM_STUDIO_URL',)
_LM_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LM_STUDIO_ENDPOINT = _val
        break
_LM_STUDIO_AVAILABLE = bool(_LM_STUDIO_ENDPOINT)
_LM_STUDIO_IMPORT_ERROR = None if _LM_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LM Studio adapter"
)


_logger = logging.getLogger("oktimas.lm_studio")


def is_lm_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LM_STUDIO_AVAILABLE


def lm_studio_memory_add(text: str, namespace: str = "lm_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the LM Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lm_studio_memory_search(query: str, namespace: str = "lm_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for LM Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lm_studio_get_info() -> dict:
    """Return LM Studio integration info for discovery/registry."""
    return {
        "name": "LM Studio",
        "repo": "https://github.com/lmstudio-ai/lmstudio.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _LM_STUDIO_AVAILABLE,
        "load_error": _LM_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lm_studio_available",
            "lm_studio_memory_add",
            "lm_studio_memory_search",
        ],
    }


__all__ = [
    "is_lm_studio_available",
    "lm_studio_memory_add",
    "lm_studio_memory_search",
    "lm_studio_get_info",
]

if _LM_STUDIO_AVAILABLE:
    _logger.info("LM Studio adapter configured")
else:
    _logger.debug("LM Studio adapter not configured")
