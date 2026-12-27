"""chainlit integration for OKTIMAS.

chainlit (Apache-2.0) [1448] — optional Python package bridge with OKTIMAS memory.
https://github.com/Chainlit/chainlit

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHAINLIT_2_AVAILABLE = False
_CHAINLIT_2_IMPORT_ERROR = None
try:
    import chainlit  # type: ignore
    _CHAINLIT_2_AVAILABLE = True
    _CHAINLIT_2_IMPORT_ERROR = None
except BaseException as exc:
    _CHAINLIT_2_AVAILABLE = False
    _CHAINLIT_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.chainlit_2")
_ENV_REQUIRED = ()


def is_chainlit_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHAINLIT_2_AVAILABLE


def chainlit_2_memory_add(text: str, namespace: str = "chainlit_2") -> str:
    """Store a note in the OKTIMAS memory layer under the chainlit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chainlit_2_memory_search(query: str, namespace: str = "chainlit_2", k: int = 3) -> list:
    """Search OKTIMAS memory for chainlit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chainlit_2_get_info() -> dict:
    """Return chainlit integration info for discovery/registry."""
    info = {
        "name": "chainlit",
        "repo": "https://github.com/Chainlit/chainlit",
        "license": "Apache-2.0",
        "package": "chainlit",
        "available": _CHAINLIT_2_AVAILABLE,
        "load_error": _CHAINLIT_2_IMPORT_ERROR,
        "capabilities": [
            "is_chainlit_2_available",
            "chainlit_2_memory_add",
            "chainlit_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_chainlit_2_available",
    "chainlit_2_memory_add",
    "chainlit_2_memory_search",
    "chainlit_2_get_info",
]

if _CHAINLIT_2_AVAILABLE:
    _logger.info("chainlit integration loaded")
else:
    _logger.debug("chainlit not available - no-op bridge")
