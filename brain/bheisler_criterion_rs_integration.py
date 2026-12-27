"""bheisler/criterion.rs integration for OKTIMAS.

bheisler/criterion.rs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bheisler/criterion.rs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BHEISLER_CRITERION_RS_URL',)
_BHEISLER_CRITERION_RS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BHEISLER_CRITERION_RS_ENDPOINT = _val
        break
_BHEISLER_CRITERION_RS_AVAILABLE = bool(_BHEISLER_CRITERION_RS_ENDPOINT)
_BHEISLER_CRITERION_RS_IMPORT_ERROR = None if _BHEISLER_CRITERION_RS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bheisler/criterion.rs adapter"
)


_logger = logging.getLogger("oktimas.bheisler_criterion_rs")


def is_bheisler_criterion_rs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BHEISLER_CRITERION_RS_AVAILABLE


def bheisler_criterion_rs_memory_add(text: str, namespace: str = "bheisler_criterion_rs") -> str:
    """Store a note in the OKTIMAS memory layer under the bheisler/criterion.rs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bheisler_criterion_rs_memory_search(query: str, namespace: str = "bheisler_criterion_rs", k: int = 3) -> list:
    """Search OKTIMAS memory for bheisler/criterion.rs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bheisler_criterion_rs_get_info() -> dict:
    """Return bheisler/criterion.rs integration info for discovery/registry."""
    return {
        "name": "bheisler/criterion.rs",
        "repo": "https://github.com/bheisler/criterion.rs",
        "license": "unverified",
        "kind": "adapter",
        "available": _BHEISLER_CRITERION_RS_AVAILABLE,
        "load_error": _BHEISLER_CRITERION_RS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bheisler_criterion_rs_available",
            "bheisler_criterion_rs_memory_add",
            "bheisler_criterion_rs_memory_search",
        ],
    }


__all__ = [
    "is_bheisler_criterion_rs_available",
    "bheisler_criterion_rs_memory_add",
    "bheisler_criterion_rs_memory_search",
    "bheisler_criterion_rs_get_info",
]

if _BHEISLER_CRITERION_RS_AVAILABLE:
    _logger.info("bheisler/criterion.rs adapter configured")
else:
    _logger.debug("bheisler/criterion.rs adapter not configured")
