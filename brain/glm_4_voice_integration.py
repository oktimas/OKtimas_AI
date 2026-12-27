"""GLM-4-Voice integration for OKTIMAS.

GLM-4-Voice (unverified) [202] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/GLM-4-Voice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLM_4_VOICE_URL',)
_GLM_4_VOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLM_4_VOICE_ENDPOINT = _val
        break
_GLM_4_VOICE_AVAILABLE = bool(_GLM_4_VOICE_ENDPOINT)
_GLM_4_VOICE_IMPORT_ERROR = None if _GLM_4_VOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLM-4-Voice adapter"
)


_logger = logging.getLogger("oktimas.glm_4_voice")


def is_glm_4_voice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLM_4_VOICE_AVAILABLE


def glm_4_voice_memory_add(text: str, namespace: str = "glm_4_voice") -> str:
    """Store a note in the OKTIMAS memory layer under the GLM-4-Voice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glm_4_voice_memory_search(query: str, namespace: str = "glm_4_voice", k: int = 3) -> list:
    """Search OKTIMAS memory for GLM-4-Voice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glm_4_voice_get_info() -> dict:
    """Return GLM-4-Voice integration info for discovery/registry."""
    return {
        "name": "GLM-4-Voice",
        "repo": "https://github.com/zai-org/GLM-4-Voice",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLM_4_VOICE_AVAILABLE,
        "load_error": _GLM_4_VOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glm_4_voice_available",
            "glm_4_voice_memory_add",
            "glm_4_voice_memory_search",
        ],
    }


__all__ = [
    "is_glm_4_voice_available",
    "glm_4_voice_memory_add",
    "glm_4_voice_memory_search",
    "glm_4_voice_get_info",
]

if _GLM_4_VOICE_AVAILABLE:
    _logger.info("GLM-4-Voice adapter configured")
else:
    _logger.debug("GLM-4-Voice adapter not configured")
