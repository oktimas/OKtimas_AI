"""dev gpt integration for OKTIMAS.

dev gpt (Apache-2.0) [42] — optional Python package bridge with OKTIMAS memory.
https://github.com/jina-ai/dev-gpt

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEV_GPT_AVAILABLE = False
_DEV_GPT_IMPORT_ERROR = None
try:
    import dev_gpt  # type: ignore
    _DEV_GPT_AVAILABLE = True
    _DEV_GPT_IMPORT_ERROR = None
except BaseException as exc:
    _DEV_GPT_AVAILABLE = False
    _DEV_GPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dev_gpt")
_ENV_REQUIRED = ('DEV_GPT_URL',)


def is_dev_gpt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEV_GPT_AVAILABLE


def dev_gpt_memory_add(text: str, namespace: str = "dev_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the dev gpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dev_gpt_memory_search(query: str, namespace: str = "dev_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for dev gpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dev_gpt_get_info() -> dict:
    """Return dev gpt integration info for discovery/registry."""
    info = {
        "name": "dev gpt",
        "repo": "https://github.com/jina-ai/dev-gpt",
        "license": "Apache-2.0",
        "package": "dev-gpt",
        "available": _DEV_GPT_AVAILABLE,
        "load_error": _DEV_GPT_IMPORT_ERROR,
        "capabilities": [
            "is_dev_gpt_available",
            "dev_gpt_memory_add",
            "dev_gpt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dev_gpt_available",
    "dev_gpt_memory_add",
    "dev_gpt_memory_search",
    "dev_gpt_get_info",
]

if _DEV_GPT_AVAILABLE:
    _logger.info("dev gpt integration loaded")
else:
    _logger.debug("dev gpt not available - no-op bridge")
