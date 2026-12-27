"""AlpacaEval integration for OKTIMAS.

AlpacaEval (Apache-2.0) [B190] — optional Python package bridge with OKTIMAS memory.
https://github.com/tatsu-lab/alpaca_eval

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ALPACA_EVAL_AVAILABLE = False
_ALPACA_EVAL_IMPORT_ERROR = None
try:
    import alpaca_eval  # type: ignore
    _ALPACA_EVAL_AVAILABLE = True
    _ALPACA_EVAL_IMPORT_ERROR = None
except Exception as exc:
    _ALPACA_EVAL_AVAILABLE = False
    _ALPACA_EVAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.alpaca_eval")
_ENV_REQUIRED = ()


def is_alpaca_eval_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ALPACA_EVAL_AVAILABLE


def alpaca_eval_memory_add(text: str, namespace: str = "alpaca_eval") -> str:
    """Store a note in the OKTIMAS memory layer under the AlpacaEval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alpaca_eval_memory_search(query: str, namespace: str = "alpaca_eval", k: int = 3) -> list:
    """Search OKTIMAS memory for AlpacaEval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alpaca_eval_get_info() -> dict:
    """Return AlpacaEval integration info for discovery/registry."""
    info = {
        "name": "AlpacaEval",
        "repo": "https://github.com/tatsu-lab/alpaca_eval",
        "license": "Apache-2.0",
        "package": "alpaca-eval",
        "available": _ALPACA_EVAL_AVAILABLE,
        "load_error": _ALPACA_EVAL_IMPORT_ERROR,
        "capabilities": [
            "is_alpaca_eval_available",
            "alpaca_eval_memory_add",
            "alpaca_eval_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_alpaca_eval_available",
    "alpaca_eval_memory_add",
    "alpaca_eval_memory_search",
    "alpaca_eval_get_info",
]

if _ALPACA_EVAL_AVAILABLE:
    _logger.info("AlpacaEval integration loaded")
else:
    _logger.debug("AlpacaEval not available - no-op bridge")
