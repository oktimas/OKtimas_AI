"""GPT4All integration for OKTIMAS.

GPT4All (MIT License) [317] — optional Python package bridge with OKTIMAS memory.
https://github.com/nomic-ai/gpt4all

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GPT4ALL_AVAILABLE = False
_GPT4ALL_IMPORT_ERROR = None
try:
    import gpt4all  # type: ignore
    _GPT4ALL_AVAILABLE = True
    _GPT4ALL_IMPORT_ERROR = None
except BaseException as exc:
    _GPT4ALL_AVAILABLE = False
    _GPT4ALL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gpt4all")
_ENV_REQUIRED = ('GPT4ALL_URL',)


def is_gpt4all_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GPT4ALL_AVAILABLE


def gpt4all_memory_add(text: str, namespace: str = "gpt4all") -> str:
    """Store a note in the OKTIMAS memory layer under the GPT4All namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt4all_memory_search(query: str, namespace: str = "gpt4all", k: int = 3) -> list:
    """Search OKTIMAS memory for GPT4All notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt4all_get_info() -> dict:
    """Return GPT4All integration info for discovery/registry."""
    info = {
        "name": "GPT4All",
        "repo": "https://github.com/nomic-ai/gpt4all",
        "license": "MIT License",
        "package": "gpt4all",
        "available": _GPT4ALL_AVAILABLE,
        "load_error": _GPT4ALL_IMPORT_ERROR,
        "capabilities": [
            "is_gpt4all_available",
            "gpt4all_memory_add",
            "gpt4all_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gpt4all_available",
    "gpt4all_memory_add",
    "gpt4all_memory_search",
    "gpt4all_get_info",
]

if _GPT4ALL_AVAILABLE:
    _logger.info("GPT4All integration loaded")
else:
    _logger.debug("GPT4All not available - no-op bridge")
