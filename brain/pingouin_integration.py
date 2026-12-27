"""raphaelvallat/pingouin integration for OKTIMAS.

raphaelvallat/pingouin (GPL-3.0) [1302] — optional Python package bridge with OKTIMAS memory.
https://github.com/raphaelvallat/pingouin

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PINGOUIN_AVAILABLE = False
_PINGOUIN_IMPORT_ERROR = None
try:
    import pingouin  # type: ignore
    _PINGOUIN_AVAILABLE = True
    _PINGOUIN_IMPORT_ERROR = None
except BaseException as exc:
    _PINGOUIN_AVAILABLE = False
    _PINGOUIN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pingouin")
_ENV_REQUIRED = ()


def is_pingouin_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PINGOUIN_AVAILABLE


def pingouin_memory_add(text: str, namespace: str = "pingouin") -> str:
    """Store a note in the OKTIMAS memory layer under the raphaelvallat/pingouin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pingouin_memory_search(query: str, namespace: str = "pingouin", k: int = 3) -> list:
    """Search OKTIMAS memory for raphaelvallat/pingouin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pingouin_get_info() -> dict:
    """Return raphaelvallat/pingouin integration info for discovery/registry."""
    info = {
        "name": "raphaelvallat/pingouin",
        "repo": "https://github.com/raphaelvallat/pingouin",
        "license": "GPL-3.0",
        "package": "pingouin",
        "available": _PINGOUIN_AVAILABLE,
        "load_error": _PINGOUIN_IMPORT_ERROR,
        "capabilities": [
            "is_pingouin_available",
            "pingouin_memory_add",
            "pingouin_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pingouin_available",
    "pingouin_memory_add",
    "pingouin_memory_search",
    "pingouin_get_info",
]

if _PINGOUIN_AVAILABLE:
    _logger.info("raphaelvallat/pingouin integration loaded")
else:
    _logger.debug("raphaelvallat/pingouin not available - no-op bridge")
