"""DeepTutor integration for OKTIMAS.

DeepTutor (Apache-2.0) [65] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/DeepTutor

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPTUTOR_URL',)
_DEEPTUTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPTUTOR_ENDPOINT = _val
        break
_DEEPTUTOR_AVAILABLE = bool(_DEEPTUTOR_ENDPOINT)
_DEEPTUTOR_IMPORT_ERROR = None if _DEEPTUTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepTutor adapter"
)


_logger = logging.getLogger("oktimas.deeptutor")


def is_deeptutor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPTUTOR_AVAILABLE


def deeptutor_memory_add(text: str, namespace: str = "deeptutor") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepTutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeptutor_memory_search(query: str, namespace: str = "deeptutor", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepTutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeptutor_get_info() -> dict:
    """Return DeepTutor integration info for discovery/registry."""
    return {
        "name": "DeepTutor",
        "repo": "https://github.com/HKUDS/DeepTutor",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DEEPTUTOR_AVAILABLE,
        "load_error": _DEEPTUTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deeptutor_available",
            "deeptutor_memory_add",
            "deeptutor_memory_search",
        ],
    }


__all__ = [
    "is_deeptutor_available",
    "deeptutor_memory_add",
    "deeptutor_memory_search",
    "deeptutor_get_info",
]

if _DEEPTUTOR_AVAILABLE:
    _logger.info("DeepTutor adapter configured")
else:
    _logger.debug("DeepTutor adapter not configured")
