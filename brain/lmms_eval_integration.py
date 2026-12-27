"""lmms-eval integration for OKTIMAS.

lmms-eval (unverified) [89] — optional Python package bridge with OKTIMAS memory.
https://github.com/EvolvingLMMs-Lab/lmms-eval

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LMMS_EVAL_AVAILABLE = False
_LMMS_EVAL_IMPORT_ERROR = None
try:
    import lmms_eval  # type: ignore
    _LMMS_EVAL_AVAILABLE = True
    _LMMS_EVAL_IMPORT_ERROR = None
except BaseException as exc:
    _LMMS_EVAL_AVAILABLE = False
    _LMMS_EVAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lmms_eval")
_ENV_REQUIRED = ('LMMS_EVAL_URL',)


def is_lmms_eval_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LMMS_EVAL_AVAILABLE


def lmms_eval_memory_add(text: str, namespace: str = "lmms_eval") -> str:
    """Store a note in the OKTIMAS memory layer under the lmms-eval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lmms_eval_memory_search(query: str, namespace: str = "lmms_eval", k: int = 3) -> list:
    """Search OKTIMAS memory for lmms-eval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lmms_eval_get_info() -> dict:
    """Return lmms-eval integration info for discovery/registry."""
    info = {
        "name": "lmms-eval",
        "repo": "https://github.com/EvolvingLMMs-Lab/lmms-eval",
        "license": "unverified",
        "package": "lmms_eval",
        "available": _LMMS_EVAL_AVAILABLE,
        "load_error": _LMMS_EVAL_IMPORT_ERROR,
        "capabilities": [
            "is_lmms_eval_available",
            "lmms_eval_memory_add",
            "lmms_eval_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lmms_eval_available",
    "lmms_eval_memory_add",
    "lmms_eval_memory_search",
    "lmms_eval_get_info",
]

if _LMMS_EVAL_AVAILABLE:
    _logger.info("lmms-eval integration loaded")
else:
    _logger.debug("lmms-eval not available - no-op bridge")
