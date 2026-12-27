"""GLM-5 integration for OKTIMAS.

GLM-5 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/GLM-5

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLM_5_URL',)
_GLM_5_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLM_5_ENDPOINT = _val
        break
_GLM_5_AVAILABLE = bool(_GLM_5_ENDPOINT)
_GLM_5_IMPORT_ERROR = None if _GLM_5_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLM-5 adapter"
)


_logger = logging.getLogger("oktimas.glm_5")


def is_glm_5_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLM_5_AVAILABLE


def glm_5_memory_add(text: str, namespace: str = "glm_5") -> str:
    """Store a note in the OKTIMAS memory layer under the GLM-5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glm_5_memory_search(query: str, namespace: str = "glm_5", k: int = 3) -> list:
    """Search OKTIMAS memory for GLM-5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glm_5_get_info() -> dict:
    """Return GLM-5 integration info for discovery/registry."""
    return {
        "name": "GLM-5",
        "repo": "https://github.com/zai-org/GLM-5",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLM_5_AVAILABLE,
        "load_error": _GLM_5_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glm_5_available",
            "glm_5_memory_add",
            "glm_5_memory_search",
        ],
    }


__all__ = [
    "is_glm_5_available",
    "glm_5_memory_add",
    "glm_5_memory_search",
    "glm_5_get_info",
]

if _GLM_5_AVAILABLE:
    _logger.info("GLM-5 adapter configured")
else:
    _logger.debug("GLM-5 adapter not configured")
