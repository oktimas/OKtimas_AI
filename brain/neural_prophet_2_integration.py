"""neuralprophet integration for OKTIMAS.

neuralprophet (MIT) [1608] — optional Python package bridge with OKTIMAS memory.
https://github.com/ourownstory/neural_prophet

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEURAL_PROPHET_2_AVAILABLE = False
_NEURAL_PROPHET_2_IMPORT_ERROR = None
try:
    import neuralprophet  # type: ignore
    _NEURAL_PROPHET_2_AVAILABLE = True
    _NEURAL_PROPHET_2_IMPORT_ERROR = None
except BaseException as exc:
    _NEURAL_PROPHET_2_AVAILABLE = False
    _NEURAL_PROPHET_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.neural_prophet_2")
_ENV_REQUIRED = ()


def is_neural_prophet_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEURAL_PROPHET_2_AVAILABLE


def neural_prophet_2_memory_add(text: str, namespace: str = "neural_prophet_2") -> str:
    """Store a note in the OKTIMAS memory layer under the neuralprophet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neural_prophet_2_memory_search(query: str, namespace: str = "neural_prophet_2", k: int = 3) -> list:
    """Search OKTIMAS memory for neuralprophet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neural_prophet_2_get_info() -> dict:
    """Return neuralprophet integration info for discovery/registry."""
    info = {
        "name": "neuralprophet",
        "repo": "https://github.com/ourownstory/neural_prophet",
        "license": "MIT",
        "package": "neuralprophet",
        "available": _NEURAL_PROPHET_2_AVAILABLE,
        "load_error": _NEURAL_PROPHET_2_IMPORT_ERROR,
        "capabilities": [
            "is_neural_prophet_2_available",
            "neural_prophet_2_memory_add",
            "neural_prophet_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_neural_prophet_2_available",
    "neural_prophet_2_memory_add",
    "neural_prophet_2_memory_search",
    "neural_prophet_2_get_info",
]

if _NEURAL_PROPHET_2_AVAILABLE:
    _logger.info("neuralprophet integration loaded")
else:
    _logger.debug("neuralprophet not available - no-op bridge")
