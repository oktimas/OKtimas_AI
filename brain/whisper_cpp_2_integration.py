"""ggml-org/whisper.cpp integration for OKTIMAS.

ggml-org/whisper.cpp (unverified) [1072] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ggml-org/whisper.cpp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_WHISPER_CPP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHISPER_CPP_2_ENDPOINT = _val
        break
_WHISPER_CPP_2_AVAILABLE = bool(_WHISPER_CPP_2_ENDPOINT)
_WHISPER_CPP_2_IMPORT_ERROR = None if _WHISPER_CPP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ggml-org/whisper.cpp adapter"
)


_logger = logging.getLogger("oktimas.whisper_cpp_2")


def is_whisper_cpp_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHISPER_CPP_2_AVAILABLE


def whisper_cpp_2_memory_add(text: str, namespace: str = "whisper_cpp_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ggml-org/whisper.cpp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whisper_cpp_2_memory_search(query: str, namespace: str = "whisper_cpp_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ggml-org/whisper.cpp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whisper_cpp_2_get_info() -> dict:
    """Return ggml-org/whisper.cpp integration info for discovery/registry."""
    return {
        "name": "ggml-org/whisper.cpp",
        "repo": "https://github.com/ggml-org/whisper.cpp",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHISPER_CPP_2_AVAILABLE,
        "load_error": _WHISPER_CPP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whisper_cpp_2_available",
            "whisper_cpp_2_memory_add",
            "whisper_cpp_2_memory_search",
        ],
    }


__all__ = [
    "is_whisper_cpp_2_available",
    "whisper_cpp_2_memory_add",
    "whisper_cpp_2_memory_search",
    "whisper_cpp_2_get_info",
]

if _WHISPER_CPP_2_AVAILABLE:
    _logger.info("ggml-org/whisper.cpp adapter configured")
else:
    _logger.debug("ggml-org/whisper.cpp adapter not configured")
