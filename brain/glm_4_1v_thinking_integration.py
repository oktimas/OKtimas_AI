"""GLM-4.1V-Thinking integration for OKTIMAS.

GLM-4.1V-Thinking (unverified) [100] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/GLM-V

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLM_4_1V_THINKING_URL',)
_GLM_4_1V_THINKING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLM_4_1V_THINKING_ENDPOINT = _val
        break
_GLM_4_1V_THINKING_AVAILABLE = bool(_GLM_4_1V_THINKING_ENDPOINT)
_GLM_4_1V_THINKING_IMPORT_ERROR = None if _GLM_4_1V_THINKING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLM-4.1V-Thinking adapter"
)


_logger = logging.getLogger("oktimas.glm_4_1v_thinking")


def is_glm_4_1v_thinking_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLM_4_1V_THINKING_AVAILABLE


def glm_4_1v_thinking_memory_add(text: str, namespace: str = "glm_4_1v_thinking") -> str:
    """Store a note in the OKTIMAS memory layer under the GLM-4.1V-Thinking namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glm_4_1v_thinking_memory_search(query: str, namespace: str = "glm_4_1v_thinking", k: int = 3) -> list:
    """Search OKTIMAS memory for GLM-4.1V-Thinking notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glm_4_1v_thinking_get_info() -> dict:
    """Return GLM-4.1V-Thinking integration info for discovery/registry."""
    return {
        "name": "GLM-4.1V-Thinking",
        "repo": "https://github.com/zai-org/GLM-V",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLM_4_1V_THINKING_AVAILABLE,
        "load_error": _GLM_4_1V_THINKING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glm_4_1v_thinking_available",
            "glm_4_1v_thinking_memory_add",
            "glm_4_1v_thinking_memory_search",
        ],
    }


__all__ = [
    "is_glm_4_1v_thinking_available",
    "glm_4_1v_thinking_memory_add",
    "glm_4_1v_thinking_memory_search",
    "glm_4_1v_thinking_get_info",
]

if _GLM_4_1V_THINKING_AVAILABLE:
    _logger.info("GLM-4.1V-Thinking adapter configured")
else:
    _logger.debug("GLM-4.1V-Thinking adapter not configured")
