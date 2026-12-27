"""THUNLP-MT/StableToolBench integration for OKTIMAS.

THUNLP-MT/StableToolBench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thunlp-mt/stabletoolbench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THUNLP_MT_STABLETOOLBENCH_URL',)
_THUNLP_MT_STABLETOOLBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THUNLP_MT_STABLETOOLBENCH_ENDPOINT = _val
        break
_THUNLP_MT_STABLETOOLBENCH_AVAILABLE = bool(_THUNLP_MT_STABLETOOLBENCH_ENDPOINT)
_THUNLP_MT_STABLETOOLBENCH_IMPORT_ERROR = None if _THUNLP_MT_STABLETOOLBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the THUNLP-MT/StableToolBench adapter"
)


_logger = logging.getLogger("oktimas.thunlp_mt_stabletoolbench")


def is_thunlp_mt_stabletoolbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THUNLP_MT_STABLETOOLBENCH_AVAILABLE


def thunlp_mt_stabletoolbench_memory_add(text: str, namespace: str = "thunlp_mt_stabletoolbench") -> str:
    """Store a note in the OKTIMAS memory layer under the THUNLP-MT/StableToolBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thunlp_mt_stabletoolbench_memory_search(query: str, namespace: str = "thunlp_mt_stabletoolbench", k: int = 3) -> list:
    """Search OKTIMAS memory for THUNLP-MT/StableToolBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thunlp_mt_stabletoolbench_get_info() -> dict:
    """Return THUNLP-MT/StableToolBench integration info for discovery/registry."""
    return {
        "name": "THUNLP-MT/StableToolBench",
        "repo": "https://github.com/thunlp-mt/stabletoolbench",
        "license": "unverified",
        "kind": "adapter",
        "available": _THUNLP_MT_STABLETOOLBENCH_AVAILABLE,
        "load_error": _THUNLP_MT_STABLETOOLBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thunlp_mt_stabletoolbench_available",
            "thunlp_mt_stabletoolbench_memory_add",
            "thunlp_mt_stabletoolbench_memory_search",
        ],
    }


__all__ = [
    "is_thunlp_mt_stabletoolbench_available",
    "thunlp_mt_stabletoolbench_memory_add",
    "thunlp_mt_stabletoolbench_memory_search",
    "thunlp_mt_stabletoolbench_get_info",
]

if _THUNLP_MT_STABLETOOLBENCH_AVAILABLE:
    _logger.info("THUNLP-MT/StableToolBench adapter configured")
else:
    _logger.debug("THUNLP-MT/StableToolBench adapter not configured")
