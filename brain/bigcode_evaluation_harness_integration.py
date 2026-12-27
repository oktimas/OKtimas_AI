"""BigCode Evaluation Harness integration for OKTIMAS.

BigCode Evaluation Harness (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigcode-project/bigcode-evaluation-harness

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIGCODE_EVALUATION_HARNESS_URL',)
_BIGCODE_EVALUATION_HARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGCODE_EVALUATION_HARNESS_ENDPOINT = _val
        break
_BIGCODE_EVALUATION_HARNESS_AVAILABLE = bool(_BIGCODE_EVALUATION_HARNESS_ENDPOINT)
_BIGCODE_EVALUATION_HARNESS_IMPORT_ERROR = None if _BIGCODE_EVALUATION_HARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BigCode Evaluation Harness adapter"
)


_logger = logging.getLogger("oktimas.bigcode_evaluation_harness")


def is_bigcode_evaluation_harness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGCODE_EVALUATION_HARNESS_AVAILABLE


def bigcode_evaluation_harness_memory_add(text: str, namespace: str = "bigcode_evaluation_harness") -> str:
    """Store a note in the OKTIMAS memory layer under the BigCode Evaluation Harness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigcode_evaluation_harness_memory_search(query: str, namespace: str = "bigcode_evaluation_harness", k: int = 3) -> list:
    """Search OKTIMAS memory for BigCode Evaluation Harness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigcode_evaluation_harness_get_info() -> dict:
    """Return BigCode Evaluation Harness integration info for discovery/registry."""
    return {
        "name": "BigCode Evaluation Harness",
        "repo": "https://github.com/bigcode-project/bigcode-evaluation-harness",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIGCODE_EVALUATION_HARNESS_AVAILABLE,
        "load_error": _BIGCODE_EVALUATION_HARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigcode_evaluation_harness_available",
            "bigcode_evaluation_harness_memory_add",
            "bigcode_evaluation_harness_memory_search",
        ],
    }


__all__ = [
    "is_bigcode_evaluation_harness_available",
    "bigcode_evaluation_harness_memory_add",
    "bigcode_evaluation_harness_memory_search",
    "bigcode_evaluation_harness_get_info",
]

if _BIGCODE_EVALUATION_HARNESS_AVAILABLE:
    _logger.info("BigCode Evaluation Harness adapter configured")
else:
    _logger.debug("BigCode Evaluation Harness adapter not configured")
