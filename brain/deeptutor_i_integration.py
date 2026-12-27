"""DeepTutor integration for OKTIMAS.

DeepTutor (Apache-2.0) [65] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/DeepTutor

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPTUTOR_I_URL',)
_DEEPTUTOR_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPTUTOR_I_ENDPOINT = _val
        break
_DEEPTUTOR_I_AVAILABLE = bool(_DEEPTUTOR_I_ENDPOINT)
_DEEPTUTOR_I_IMPORT_ERROR = None if _DEEPTUTOR_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepTutor adapter"
)


_logger = logging.getLogger("oktimas.deeptutor_i")


def is_deeptutor_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPTUTOR_I_AVAILABLE


def deeptutor_i_memory_add(text: str, namespace: str = "deeptutor_i") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepTutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeptutor_i_memory_search(query: str, namespace: str = "deeptutor_i", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepTutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeptutor_i_get_info() -> dict:
    """Return DeepTutor integration info for discovery/registry."""
    return {
        "name": "DeepTutor",
        "repo": "https://github.com/HKUDS/DeepTutor",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DEEPTUTOR_I_AVAILABLE,
        "load_error": _DEEPTUTOR_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deeptutor_i_available",
            "deeptutor_i_memory_add",
            "deeptutor_i_memory_search",
        ],
    }


__all__ = [
    "is_deeptutor_i_available",
    "deeptutor_i_memory_add",
    "deeptutor_i_memory_search",
    "deeptutor_i_get_info",
]

if _DEEPTUTOR_I_AVAILABLE:
    _logger.info("DeepTutor adapter configured")
else:
    _logger.debug("DeepTutor adapter not configured")
