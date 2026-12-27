"""gpt engineer integration for OKTIMAS.

gpt engineer (MIT) [8] — optional Python package bridge with OKTIMAS memory.
https://github.com/AntonOsika/gpt-engineer

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GPT_ENGINEER_H_AVAILABLE = False
_GPT_ENGINEER_H_IMPORT_ERROR = None
try:
    import gpt_engineer  # type: ignore
    _GPT_ENGINEER_H_AVAILABLE = True
    _GPT_ENGINEER_H_IMPORT_ERROR = None
except BaseException as exc:
    _GPT_ENGINEER_H_AVAILABLE = False
    _GPT_ENGINEER_H_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gpt_engineer_h")
_ENV_REQUIRED = ('GPT_ENGINEER_H_URL',)


def is_gpt_engineer_h_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GPT_ENGINEER_H_AVAILABLE


def gpt_engineer_h_memory_add(text: str, namespace: str = "gpt_engineer_h") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt engineer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_engineer_h_memory_search(query: str, namespace: str = "gpt_engineer_h", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt engineer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_engineer_h_get_info() -> dict:
    """Return gpt engineer integration info for discovery/registry."""
    info = {
        "name": "gpt engineer",
        "repo": "https://github.com/AntonOsika/gpt-engineer",
        "license": "MIT",
        "package": "gpt-engineer",
        "available": _GPT_ENGINEER_H_AVAILABLE,
        "load_error": _GPT_ENGINEER_H_IMPORT_ERROR,
        "capabilities": [
            "is_gpt_engineer_h_available",
            "gpt_engineer_h_memory_add",
            "gpt_engineer_h_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gpt_engineer_h_available",
    "gpt_engineer_h_memory_add",
    "gpt_engineer_h_memory_search",
    "gpt_engineer_h_get_info",
]

if _GPT_ENGINEER_H_AVAILABLE:
    _logger.info("gpt engineer integration loaded")
else:
    _logger.debug("gpt engineer not available - no-op bridge")
