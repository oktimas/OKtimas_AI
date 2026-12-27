"""Logfire integration for OKTIMAS.

Logfire (MIT) [B240] — optional Python package bridge with OKTIMAS memory.
https://github.com/pydantic/logfire

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

from brain.lazy_optional import OptionalModule

# Logfire pulls opentelemetry (~1.2s at import), so it is probed on first use.
_LOGFIRE = OptionalModule("logfire")


def is_logfire_available() -> bool:
    """Return True when the upstream package can be imported."""
    return _LOGFIRE.available()


_logger = logging.getLogger("oktimas.logfire")
_ENV_REQUIRED = ('LOGFIRE_TOKEN',)


def logfire_memory_add(text: str, namespace: str = "logfire") -> str:
    """Store a note in the OKTIMAS memory layer under the Logfire namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def logfire_memory_search(query: str, namespace: str = "logfire", k: int = 3) -> list:
    """Search OKTIMAS memory for Logfire notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def logfire_get_info() -> dict:
    """Return Logfire integration info for discovery/registry."""
    info = {
        "name": "Logfire",
        "repo": "https://github.com/pydantic/logfire",
        "license": "MIT",
        "package": "logfire",
        "available": _LOGFIRE.available(),
        "load_error": _LOGFIRE.error,
        "capabilities": [
            "is_logfire_available",
            "logfire_memory_add",
            "logfire_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_logfire_available",
    "logfire_memory_add",
    "logfire_memory_search",
    "logfire_get_info",
]

# Never probe at import: boot must stay fast.
if _LOGFIRE.probed():
    _logger.debug("Logfire bridge ready (already probed)")
else:
    _logger.debug("Logfire deferred until first use")
