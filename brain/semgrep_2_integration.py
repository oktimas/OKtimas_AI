"""semgrep integration for OKTIMAS.

semgrep (unverified) [1508] — optional Python package bridge with OKTIMAS memory.
https://github.com/semgrep/semgrep

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEMGREP_2_AVAILABLE = False
_SEMGREP_2_IMPORT_ERROR = None
try:
    import semgrep  # type: ignore
    _SEMGREP_2_AVAILABLE = True
    _SEMGREP_2_IMPORT_ERROR = None
except BaseException as exc:
    _SEMGREP_2_AVAILABLE = False
    _SEMGREP_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.semgrep_2")
_ENV_REQUIRED = ()


def is_semgrep_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEMGREP_2_AVAILABLE


def semgrep_2_memory_add(text: str, namespace: str = "semgrep_2") -> str:
    """Store a note in the OKTIMAS memory layer under the semgrep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semgrep_2_memory_search(query: str, namespace: str = "semgrep_2", k: int = 3) -> list:
    """Search OKTIMAS memory for semgrep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semgrep_2_get_info() -> dict:
    """Return semgrep integration info for discovery/registry."""
    info = {
        "name": "semgrep",
        "repo": "https://github.com/semgrep/semgrep",
        "license": "unverified",
        "package": "semgrep",
        "available": _SEMGREP_2_AVAILABLE,
        "load_error": _SEMGREP_2_IMPORT_ERROR,
        "capabilities": [
            "is_semgrep_2_available",
            "semgrep_2_memory_add",
            "semgrep_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_semgrep_2_available",
    "semgrep_2_memory_add",
    "semgrep_2_memory_search",
    "semgrep_2_get_info",
]

if _SEMGREP_2_AVAILABLE:
    _logger.info("semgrep integration loaded")
else:
    _logger.debug("semgrep not available - no-op bridge")
