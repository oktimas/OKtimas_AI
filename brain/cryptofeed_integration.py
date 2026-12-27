"""cryptofeed integration for OKTIMAS.

cryptofeed (unverified) [510] — optional Python package bridge with OKTIMAS memory.
https://github.com/bmoscon/cryptofeed

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CRYPTOFEED_AVAILABLE = False
_CRYPTOFEED_IMPORT_ERROR = None
try:
    import cryptofeed  # type: ignore
    _CRYPTOFEED_AVAILABLE = True
    _CRYPTOFEED_IMPORT_ERROR = None
except BaseException as exc:
    _CRYPTOFEED_AVAILABLE = False
    _CRYPTOFEED_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cryptofeed")
_ENV_REQUIRED = ('CRYPTOFEED_URL',)


def is_cryptofeed_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CRYPTOFEED_AVAILABLE


def cryptofeed_memory_add(text: str, namespace: str = "cryptofeed") -> str:
    """Store a note in the OKTIMAS memory layer under the cryptofeed namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cryptofeed_memory_search(query: str, namespace: str = "cryptofeed", k: int = 3) -> list:
    """Search OKTIMAS memory for cryptofeed notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cryptofeed_get_info() -> dict:
    """Return cryptofeed integration info for discovery/registry."""
    info = {
        "name": "cryptofeed",
        "repo": "https://github.com/bmoscon/cryptofeed",
        "license": "unverified",
        "package": "cryptofeed",
        "available": _CRYPTOFEED_AVAILABLE,
        "load_error": _CRYPTOFEED_IMPORT_ERROR,
        "capabilities": [
            "is_cryptofeed_available",
            "cryptofeed_memory_add",
            "cryptofeed_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cryptofeed_available",
    "cryptofeed_memory_add",
    "cryptofeed_memory_search",
    "cryptofeed_get_info",
]

if _CRYPTOFEED_AVAILABLE:
    _logger.info("cryptofeed integration loaded")
else:
    _logger.debug("cryptofeed not available - no-op bridge")
