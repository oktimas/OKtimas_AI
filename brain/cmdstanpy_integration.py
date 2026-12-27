"""Stan integration for OKTIMAS.

Stan (BSD-3-Clause) [B320] — optional Python package bridge with OKTIMAS memory.
https://github.com/stan-dev/stan

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CMDSTANPY_AVAILABLE = False
_CMDSTANPY_IMPORT_ERROR = None
try:
    import cmdstanpy  # type: ignore
    _CMDSTANPY_AVAILABLE = True
    _CMDSTANPY_IMPORT_ERROR = None
except Exception as exc:
    _CMDSTANPY_AVAILABLE = False
    _CMDSTANPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cmdstanpy")
_ENV_REQUIRED = ()


def is_cmdstanpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CMDSTANPY_AVAILABLE


def cmdstanpy_memory_add(text: str, namespace: str = "cmdstanpy") -> str:
    """Store a note in the OKTIMAS memory layer under the Stan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cmdstanpy_memory_search(query: str, namespace: str = "cmdstanpy", k: int = 3) -> list:
    """Search OKTIMAS memory for Stan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cmdstanpy_get_info() -> dict:
    """Return Stan integration info for discovery/registry."""
    info = {
        "name": "Stan",
        "repo": "https://github.com/stan-dev/stan",
        "license": "BSD-3-Clause",
        "package": "cmdstanpy",
        "available": _CMDSTANPY_AVAILABLE,
        "load_error": _CMDSTANPY_IMPORT_ERROR,
        "capabilities": [
            "is_cmdstanpy_available",
            "cmdstanpy_memory_add",
            "cmdstanpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cmdstanpy_available",
    "cmdstanpy_memory_add",
    "cmdstanpy_memory_search",
    "cmdstanpy_get_info",
]

if _CMDSTANPY_AVAILABLE:
    _logger.info("Stan integration loaded")
else:
    _logger.debug("Stan not available - no-op bridge")
