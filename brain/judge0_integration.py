"""Judge0 integration for OKTIMAS.

Judge0 (MIT License) [372] — optional Python package bridge with OKTIMAS memory.
https://github.com/judge0/judge0

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JUDGE0_AVAILABLE = False
_JUDGE0_IMPORT_ERROR = None
try:
    import judge0  # type: ignore
    _JUDGE0_AVAILABLE = True
    _JUDGE0_IMPORT_ERROR = None
except BaseException as exc:
    _JUDGE0_AVAILABLE = False
    _JUDGE0_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.judge0")
_ENV_REQUIRED = ('JUDGE0_URL',)


def is_judge0_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JUDGE0_AVAILABLE


def judge0_memory_add(text: str, namespace: str = "judge0") -> str:
    """Store a note in the OKTIMAS memory layer under the Judge0 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def judge0_memory_search(query: str, namespace: str = "judge0", k: int = 3) -> list:
    """Search OKTIMAS memory for Judge0 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def judge0_get_info() -> dict:
    """Return Judge0 integration info for discovery/registry."""
    info = {
        "name": "Judge0",
        "repo": "https://github.com/judge0/judge0",
        "license": "MIT License",
        "package": "judge0",
        "available": _JUDGE0_AVAILABLE,
        "load_error": _JUDGE0_IMPORT_ERROR,
        "capabilities": [
            "is_judge0_available",
            "judge0_memory_add",
            "judge0_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_judge0_available",
    "judge0_memory_add",
    "judge0_memory_search",
    "judge0_get_info",
]

if _JUDGE0_AVAILABLE:
    _logger.info("Judge0 integration loaded")
else:
    _logger.debug("Judge0 not available - no-op bridge")
