"""icip-cas/LiveMCPBench integration for OKTIMAS.

icip-cas/LiveMCPBench (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/icip-cas/LiveMCPBench

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ICIP_CAS_LIVEMCPBENCH_URL',)
_ICIP_CAS_LIVEMCPBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICIP_CAS_LIVEMCPBENCH_ENDPOINT = _val
        break
_ICIP_CAS_LIVEMCPBENCH_AVAILABLE = bool(_ICIP_CAS_LIVEMCPBENCH_ENDPOINT)
_ICIP_CAS_LIVEMCPBENCH_IMPORT_ERROR = None if _ICIP_CAS_LIVEMCPBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the icip-cas/LiveMCPBench adapter"
)


_logger = logging.getLogger("oktimas.icip_cas_livemcpbench")


def is_icip_cas_livemcpbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICIP_CAS_LIVEMCPBENCH_AVAILABLE


def icip_cas_livemcpbench_memory_add(text: str, namespace: str = "icip_cas_livemcpbench") -> str:
    """Store a note in the OKTIMAS memory layer under the icip-cas/LiveMCPBench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def icip_cas_livemcpbench_memory_search(query: str, namespace: str = "icip_cas_livemcpbench", k: int = 3) -> list:
    """Search OKTIMAS memory for icip-cas/LiveMCPBench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def icip_cas_livemcpbench_get_info() -> dict:
    """Return icip-cas/LiveMCPBench integration info for discovery/registry."""
    return {
        "name": "icip-cas/LiveMCPBench",
        "repo": "https://github.com/icip-cas/LiveMCPBench",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICIP_CAS_LIVEMCPBENCH_AVAILABLE,
        "load_error": _ICIP_CAS_LIVEMCPBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_icip_cas_livemcpbench_available",
            "icip_cas_livemcpbench_memory_add",
            "icip_cas_livemcpbench_memory_search",
        ],
    }


__all__ = [
    "is_icip_cas_livemcpbench_available",
    "icip_cas_livemcpbench_memory_add",
    "icip_cas_livemcpbench_memory_search",
    "icip_cas_livemcpbench_get_info",
]

if _ICIP_CAS_LIVEMCPBENCH_AVAILABLE:
    _logger.info("icip-cas/LiveMCPBench adapter configured")
else:
    _logger.debug("icip-cas/LiveMCPBench adapter not configured")
