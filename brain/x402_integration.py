"""x402 integration for OKTIMAS.

x402 (unverified) [482] — optional Python package bridge with OKTIMAS memory.
https://github.com/coinbase/x402

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_X402_AVAILABLE = False
_X402_IMPORT_ERROR = None
try:
    import x402  # type: ignore
    _X402_AVAILABLE = True
    _X402_IMPORT_ERROR = None
except BaseException as exc:
    _X402_AVAILABLE = False
    _X402_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.x402")
_ENV_REQUIRED = ('X402_URL',)


def is_x402_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _X402_AVAILABLE


def x402_memory_add(text: str, namespace: str = "x402") -> str:
    """Store a note in the OKTIMAS memory layer under the x402 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def x402_memory_search(query: str, namespace: str = "x402", k: int = 3) -> list:
    """Search OKTIMAS memory for x402 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def x402_get_info() -> dict:
    """Return x402 integration info for discovery/registry."""
    info = {
        "name": "x402",
        "repo": "https://github.com/coinbase/x402",
        "license": "unverified",
        "package": "x402",
        "available": _X402_AVAILABLE,
        "load_error": _X402_IMPORT_ERROR,
        "capabilities": [
            "is_x402_available",
            "x402_memory_add",
            "x402_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_x402_available",
    "x402_memory_add",
    "x402_memory_search",
    "x402_get_info",
]

if _X402_AVAILABLE:
    _logger.info("x402 integration loaded")
else:
    _logger.debug("x402 not available - no-op bridge")
