"""Stability-AI/stable-audio-tools integration for OKTIMAS.

Stability-AI/stable-audio-tools (MIT) [1644] — optional Python package bridge with OKTIMAS memory.
https://github.com/Stability-AI/stable-audio-tools

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_STABLE_AUDIO_TOOLS_AVAILABLE = False
_STABLE_AUDIO_TOOLS_IMPORT_ERROR = None
try:
    import stable_audio_tools  # type: ignore
    _STABLE_AUDIO_TOOLS_AVAILABLE = True
    _STABLE_AUDIO_TOOLS_IMPORT_ERROR = None
except Exception as exc:
    _STABLE_AUDIO_TOOLS_AVAILABLE = False
    _STABLE_AUDIO_TOOLS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.stable_audio_tools")
_ENV_REQUIRED = ()


def is_stable_audio_tools_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _STABLE_AUDIO_TOOLS_AVAILABLE


def stable_audio_tools_memory_add(text: str, namespace: str = "stable_audio_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the Stability-AI/stable-audio-tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stable_audio_tools_memory_search(query: str, namespace: str = "stable_audio_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for Stability-AI/stable-audio-tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stable_audio_tools_get_info() -> dict:
    """Return Stability-AI/stable-audio-tools integration info for discovery/registry."""
    info = {
        "name": "Stability-AI/stable-audio-tools",
        "repo": "https://github.com/Stability-AI/stable-audio-tools",
        "license": "MIT",
        "package": "stable-audio-tools",
        "available": _STABLE_AUDIO_TOOLS_AVAILABLE,
        "load_error": _STABLE_AUDIO_TOOLS_IMPORT_ERROR,
        "capabilities": [
            "is_stable_audio_tools_available",
            "stable_audio_tools_memory_add",
            "stable_audio_tools_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_stable_audio_tools_available",
    "stable_audio_tools_memory_add",
    "stable_audio_tools_memory_search",
    "stable_audio_tools_get_info",
]

if _STABLE_AUDIO_TOOLS_AVAILABLE:
    _logger.info("Stability-AI/stable-audio-tools integration loaded")
else:
    _logger.debug("Stability-AI/stable-audio-tools not available - no-op bridge")
