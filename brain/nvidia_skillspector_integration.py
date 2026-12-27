"""SkillSpector integration for OKTIMAS.

SkillSpector (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nvidia/skillspector

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NVIDIA_SKILLSPECTOR_URL',)
_NVIDIA_SKILLSPECTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NVIDIA_SKILLSPECTOR_ENDPOINT = _val
        break
_NVIDIA_SKILLSPECTOR_AVAILABLE = bool(_NVIDIA_SKILLSPECTOR_ENDPOINT)
_NVIDIA_SKILLSPECTOR_IMPORT_ERROR = None if _NVIDIA_SKILLSPECTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SkillSpector adapter"
)


_logger = logging.getLogger("oktimas.nvidia_skillspector")


def is_nvidia_skillspector_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NVIDIA_SKILLSPECTOR_AVAILABLE


def nvidia_skillspector_memory_add(text: str, namespace: str = "nvidia_skillspector") -> str:
    """Store a note in the OKTIMAS memory layer under the SkillSpector namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nvidia_skillspector_memory_search(query: str, namespace: str = "nvidia_skillspector", k: int = 3) -> list:
    """Search OKTIMAS memory for SkillSpector notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nvidia_skillspector_get_info() -> dict:
    """Return SkillSpector integration info for discovery/registry."""
    return {
        "name": "SkillSpector",
        "repo": "https://github.com/nvidia/skillspector",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _NVIDIA_SKILLSPECTOR_AVAILABLE,
        "load_error": _NVIDIA_SKILLSPECTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nvidia_skillspector_available",
            "nvidia_skillspector_memory_add",
            "nvidia_skillspector_memory_search",
        ],
    }


__all__ = [
    "is_nvidia_skillspector_available",
    "nvidia_skillspector_memory_add",
    "nvidia_skillspector_memory_search",
    "nvidia_skillspector_get_info",
]

if _NVIDIA_SKILLSPECTOR_AVAILABLE:
    _logger.info("SkillSpector adapter configured")
else:
    _logger.debug("SkillSpector adapter not configured")
