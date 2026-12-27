"""HumanEval integration for OKTIMAS.

HumanEval (MIT) [B193] — optional Python package bridge with OKTIMAS memory.
https://github.com/openai/human-eval

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HUMAN_EVAL_AVAILABLE = False
_HUMAN_EVAL_IMPORT_ERROR = None
try:
    import human_eval  # type: ignore
    _HUMAN_EVAL_AVAILABLE = True
    _HUMAN_EVAL_IMPORT_ERROR = None
except Exception as exc:
    _HUMAN_EVAL_AVAILABLE = False
    _HUMAN_EVAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.human_eval")
_ENV_REQUIRED = ()


def is_human_eval_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HUMAN_EVAL_AVAILABLE


def human_eval_memory_add(text: str, namespace: str = "human_eval") -> str:
    """Store a note in the OKTIMAS memory layer under the HumanEval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def human_eval_memory_search(query: str, namespace: str = "human_eval", k: int = 3) -> list:
    """Search OKTIMAS memory for HumanEval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def human_eval_get_info() -> dict:
    """Return HumanEval integration info for discovery/registry."""
    info = {
        "name": "HumanEval",
        "repo": "https://github.com/openai/human-eval",
        "license": "MIT",
        "package": "human-eval",
        "available": _HUMAN_EVAL_AVAILABLE,
        "load_error": _HUMAN_EVAL_IMPORT_ERROR,
        "capabilities": [
            "is_human_eval_available",
            "human_eval_memory_add",
            "human_eval_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_human_eval_available",
    "human_eval_memory_add",
    "human_eval_memory_search",
    "human_eval_get_info",
]

if _HUMAN_EVAL_AVAILABLE:
    _logger.info("HumanEval integration loaded")
else:
    _logger.debug("HumanEval not available - no-op bridge")
