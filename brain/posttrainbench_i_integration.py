"""PostTrainBench integration for OKTIMAS.

PostTrainBench (MIT) [57] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aisa-group/PostTrainBench

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POSTTRAINBENCH_I_URL',)
_POSTTRAINBENCH_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POSTTRAINBENCH_I_ENDPOINT = _val
        break
_POSTTRAINBENCH_I_AVAILABLE = bool(_POSTTRAINBENCH_I_ENDPOINT)
_POSTTRAINBENCH_I_IMPORT_ERROR = None if _POSTTRAINBENCH_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PostTrainBench adapter"
)


_logger = logging.getLogger("oktimas.posttrainbench_i")


def is_posttrainbench_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POSTTRAINBENCH_I_AVAILABLE


def posttrainbench_i_memory_add(text: str, namespace: str = "posttrainbench_i") -> str:
    """Store a note in the OKTIMAS memory layer under the PostTrainBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def posttrainbench_i_memory_search(query: str, namespace: str = "posttrainbench_i", k: int = 3) -> list:
    """Search OKTIMAS memory for PostTrainBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def posttrainbench_i_get_info() -> dict:
    """Return PostTrainBench integration info for discovery/registry."""
    return {
        "name": "PostTrainBench",
        "repo": "https://github.com/aisa-group/PostTrainBench",
        "license": "MIT",
        "kind": "adapter",
        "available": _POSTTRAINBENCH_I_AVAILABLE,
        "load_error": _POSTTRAINBENCH_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_posttrainbench_i_available",
            "posttrainbench_i_memory_add",
            "posttrainbench_i_memory_search",
        ],
    }


__all__ = [
    "is_posttrainbench_i_available",
    "posttrainbench_i_memory_add",
    "posttrainbench_i_memory_search",
    "posttrainbench_i_get_info",
]

if _POSTTRAINBENCH_I_AVAILABLE:
    _logger.info("PostTrainBench adapter configured")
else:
    _logger.debug("PostTrainBench adapter not configured")
