"""CogVLM integration for OKTIMAS.

CogVLM (unverified) [910] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/CogVLM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COGVLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGVLM_ENDPOINT = _val
        break
_COGVLM_AVAILABLE = bool(_COGVLM_ENDPOINT)
_COGVLM_IMPORT_ERROR = None if _COGVLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CogVLM adapter"
)


_logger = logging.getLogger("oktimas.cogvlm")


def is_cogvlm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGVLM_AVAILABLE


def cogvlm_memory_add(text: str, namespace: str = "cogvlm") -> str:
    """Store a note in the OKTIMAS memory layer under the CogVLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cogvlm_memory_search(query: str, namespace: str = "cogvlm", k: int = 3) -> list:
    """Search OKTIMAS memory for CogVLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cogvlm_get_info() -> dict:
    """Return CogVLM integration info for discovery/registry."""
    return {
        "name": "CogVLM",
        "repo": "https://github.com/zai-org/CogVLM",
        "license": "unverified",
        "kind": "adapter",
        "available": _COGVLM_AVAILABLE,
        "load_error": _COGVLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cogvlm_available",
            "cogvlm_memory_add",
            "cogvlm_memory_search",
        ],
    }


__all__ = [
    "is_cogvlm_available",
    "cogvlm_memory_add",
    "cogvlm_memory_search",
    "cogvlm_get_info",
]

if _COGVLM_AVAILABLE:
    _logger.info("CogVLM adapter configured")
else:
    _logger.debug("CogVLM adapter not configured")
