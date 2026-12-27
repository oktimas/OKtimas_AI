"""kube-bench integration for OKTIMAS.

kube-bench (unverified) [434] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aquasecurity/kube-bench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KUBE_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUBE_BENCH_ENDPOINT = _val
        break
_KUBE_BENCH_AVAILABLE = bool(_KUBE_BENCH_ENDPOINT)
_KUBE_BENCH_IMPORT_ERROR = None if _KUBE_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kube-bench adapter"
)


_logger = logging.getLogger("oktimas.kube_bench")


def is_kube_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUBE_BENCH_AVAILABLE


def kube_bench_memory_add(text: str, namespace: str = "kube_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the kube-bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kube_bench_memory_search(query: str, namespace: str = "kube_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for kube-bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kube_bench_get_info() -> dict:
    """Return kube-bench integration info for discovery/registry."""
    return {
        "name": "kube-bench",
        "repo": "https://github.com/aquasecurity/kube-bench",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUBE_BENCH_AVAILABLE,
        "load_error": _KUBE_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kube_bench_available",
            "kube_bench_memory_add",
            "kube_bench_memory_search",
        ],
    }


__all__ = [
    "is_kube_bench_available",
    "kube_bench_memory_add",
    "kube_bench_memory_search",
    "kube_bench_get_info",
]

if _KUBE_BENCH_AVAILABLE:
    _logger.info("kube-bench adapter configured")
else:
    _logger.debug("kube-bench adapter not configured")
