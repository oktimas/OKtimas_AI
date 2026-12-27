"""CogVLM2 integration for OKTIMAS.

CogVLM2 (unverified) [101] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/CogVLM2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COGVLM2_URL',)
_COGVLM2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGVLM2_ENDPOINT = _val
        break
_COGVLM2_AVAILABLE = bool(_COGVLM2_ENDPOINT)
_COGVLM2_IMPORT_ERROR = None if _COGVLM2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CogVLM2 adapter"
)


_logger = logging.getLogger("oktimas.cogvlm2")


def is_cogvlm2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGVLM2_AVAILABLE


def cogvlm2_memory_add(text: str, namespace: str = "cogvlm2") -> str:
    """Store a note in the OKTIMAS memory layer under the CogVLM2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cogvlm2_memory_search(query: str, namespace: str = "cogvlm2", k: int = 3) -> list:
    """Search OKTIMAS memory for CogVLM2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cogvlm2_get_info() -> dict:
    """Return CogVLM2 integration info for discovery/registry."""
    return {
        "name": "CogVLM2",
        "repo": "https://github.com/zai-org/CogVLM2",
        "license": "unverified",
        "kind": "adapter",
        "available": _COGVLM2_AVAILABLE,
        "load_error": _COGVLM2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cogvlm2_available",
            "cogvlm2_memory_add",
            "cogvlm2_memory_search",
        ],
    }


__all__ = [
    "is_cogvlm2_available",
    "cogvlm2_memory_add",
    "cogvlm2_memory_search",
    "cogvlm2_get_info",
]

if _COGVLM2_AVAILABLE:
    _logger.info("CogVLM2 adapter configured")
else:
    _logger.debug("CogVLM2 adapter not configured")
