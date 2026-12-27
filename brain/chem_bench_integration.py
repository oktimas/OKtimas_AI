"""ChemBench integration for OKTIMAS.

ChemBench (unverified) [1027] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lamalab-org/chembench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CHEM_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHEM_BENCH_ENDPOINT = _val
        break
_CHEM_BENCH_AVAILABLE = bool(_CHEM_BENCH_ENDPOINT)
_CHEM_BENCH_IMPORT_ERROR = None if _CHEM_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChemBench adapter"
)


_logger = logging.getLogger("oktimas.chem_bench")


def is_chem_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHEM_BENCH_AVAILABLE


def chem_bench_memory_add(text: str, namespace: str = "chem_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the ChemBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chem_bench_memory_search(query: str, namespace: str = "chem_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for ChemBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chem_bench_get_info() -> dict:
    """Return ChemBench integration info for discovery/registry."""
    return {
        "name": "ChemBench",
        "repo": "https://github.com/lamalab-org/chembench",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHEM_BENCH_AVAILABLE,
        "load_error": _CHEM_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chem_bench_available",
            "chem_bench_memory_add",
            "chem_bench_memory_search",
        ],
    }


__all__ = [
    "is_chem_bench_available",
    "chem_bench_memory_add",
    "chem_bench_memory_search",
    "chem_bench_get_info",
]

if _CHEM_BENCH_AVAILABLE:
    _logger.info("ChemBench adapter configured")
else:
    _logger.debug("ChemBench adapter not configured")
