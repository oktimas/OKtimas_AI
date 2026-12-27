"""sinaptik-ai/pandas-ai integration for OKTIMAS.

sinaptik-ai/pandas-ai (MIT) [1228] — optional Python package bridge with OKTIMAS memory.
https://github.com/sinaptik-ai/pandas-ai

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDAS_AI_AVAILABLE = False
_PANDAS_AI_IMPORT_ERROR = None
try:
    import pandasai  # type: ignore
    _PANDAS_AI_AVAILABLE = True
    _PANDAS_AI_IMPORT_ERROR = None
except BaseException as exc:
    _PANDAS_AI_AVAILABLE = False
    _PANDAS_AI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandas_ai")
_ENV_REQUIRED = ()


def is_pandas_ai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDAS_AI_AVAILABLE


def pandas_ai_memory_add(text: str, namespace: str = "pandas_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the sinaptik-ai/pandas-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandas_ai_memory_search(query: str, namespace: str = "pandas_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for sinaptik-ai/pandas-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandas_ai_get_info() -> dict:
    """Return sinaptik-ai/pandas-ai integration info for discovery/registry."""
    info = {
        "name": "sinaptik-ai/pandas-ai",
        "repo": "https://github.com/sinaptik-ai/pandas-ai",
        "license": "MIT",
        "package": "pandasai",
        "available": _PANDAS_AI_AVAILABLE,
        "load_error": _PANDAS_AI_IMPORT_ERROR,
        "capabilities": [
            "is_pandas_ai_available",
            "pandas_ai_memory_add",
            "pandas_ai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandas_ai_available",
    "pandas_ai_memory_add",
    "pandas_ai_memory_search",
    "pandas_ai_get_info",
]

if _PANDAS_AI_AVAILABLE:
    _logger.info("sinaptik-ai/pandas-ai integration loaded")
else:
    _logger.debug("sinaptik-ai/pandas-ai not available - no-op bridge")
