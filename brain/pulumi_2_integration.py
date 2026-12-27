"""pulumi integration for OKTIMAS.

pulumi (Apache-2.0) [1396] — optional Python package bridge with OKTIMAS memory.
https://github.com/pulumi/pulumi

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PULUMI_2_AVAILABLE = False
_PULUMI_2_IMPORT_ERROR = None
try:
    import pulumi  # type: ignore
    _PULUMI_2_AVAILABLE = True
    _PULUMI_2_IMPORT_ERROR = None
except BaseException as exc:
    _PULUMI_2_AVAILABLE = False
    _PULUMI_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pulumi_2")
_ENV_REQUIRED = ()


def is_pulumi_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PULUMI_2_AVAILABLE


def pulumi_2_memory_add(text: str, namespace: str = "pulumi_2") -> str:
    """Store a note in the OKTIMAS memory layer under the pulumi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pulumi_2_memory_search(query: str, namespace: str = "pulumi_2", k: int = 3) -> list:
    """Search OKTIMAS memory for pulumi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pulumi_2_get_info() -> dict:
    """Return pulumi integration info for discovery/registry."""
    info = {
        "name": "pulumi",
        "repo": "https://github.com/pulumi/pulumi",
        "license": "Apache-2.0",
        "package": "pulumi",
        "available": _PULUMI_2_AVAILABLE,
        "load_error": _PULUMI_2_IMPORT_ERROR,
        "capabilities": [
            "is_pulumi_2_available",
            "pulumi_2_memory_add",
            "pulumi_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pulumi_2_available",
    "pulumi_2_memory_add",
    "pulumi_2_memory_search",
    "pulumi_2_get_info",
]

if _PULUMI_2_AVAILABLE:
    _logger.info("pulumi integration loaded")
else:
    _logger.debug("pulumi not available - no-op bridge")
