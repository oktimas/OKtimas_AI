"""LlamaParse integration for OKTIMAS.

LlamaParse (MIT) [B53] — optional Python package bridge with OKTIMAS memory.
https://github.com/run-llama/llama_parse

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLAMA_PARSE_AVAILABLE = False
_LLAMA_PARSE_IMPORT_ERROR = None
try:
    import llama_parse  # type: ignore
    _LLAMA_PARSE_AVAILABLE = True
    _LLAMA_PARSE_IMPORT_ERROR = None
except Exception as exc:
    _LLAMA_PARSE_AVAILABLE = False
    _LLAMA_PARSE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llama_parse")
_ENV_REQUIRED = ('LLAMA_CLOUD_API_KEY',)


def is_llama_parse_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLAMA_PARSE_AVAILABLE


def llama_parse_memory_add(text: str, namespace: str = "llama_parse") -> str:
    """Store a note in the OKTIMAS memory layer under the LlamaParse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_parse_memory_search(query: str, namespace: str = "llama_parse", k: int = 3) -> list:
    """Search OKTIMAS memory for LlamaParse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_parse_get_info() -> dict:
    """Return LlamaParse integration info for discovery/registry."""
    info = {
        "name": "LlamaParse",
        "repo": "https://github.com/run-llama/llama_parse",
        "license": "MIT",
        "package": "llama-parse",
        "available": _LLAMA_PARSE_AVAILABLE,
        "load_error": _LLAMA_PARSE_IMPORT_ERROR,
        "capabilities": [
            "is_llama_parse_available",
            "llama_parse_memory_add",
            "llama_parse_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llama_parse_available",
    "llama_parse_memory_add",
    "llama_parse_memory_search",
    "llama_parse_get_info",
]

if _LLAMA_PARSE_AVAILABLE:
    _logger.info("LlamaParse integration loaded")
else:
    _logger.debug("LlamaParse not available - no-op bridge")
