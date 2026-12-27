"""Agent Security Bench integration for OKTIMAS.

Agent Security Bench (unverified) [468] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agiresearch/ASB

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SECURITY_BENCH_URL',)
_AGENT_SECURITY_BENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SECURITY_BENCH_ENDPOINT = _val
        break
_AGENT_SECURITY_BENCH_AVAILABLE = bool(_AGENT_SECURITY_BENCH_ENDPOINT)
_AGENT_SECURITY_BENCH_IMPORT_ERROR = None if _AGENT_SECURITY_BENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Security Bench adapter"
)


_logger = logging.getLogger("oktimas.agent_security_bench")


def is_agent_security_bench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SECURITY_BENCH_AVAILABLE


def agent_security_bench_memory_add(text: str, namespace: str = "agent_security_bench") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Security Bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_security_bench_memory_search(query: str, namespace: str = "agent_security_bench", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Security Bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_security_bench_get_info() -> dict:
    """Return Agent Security Bench integration info for discovery/registry."""
    return {
        "name": "Agent Security Bench",
        "repo": "https://github.com/agiresearch/ASB",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_SECURITY_BENCH_AVAILABLE,
        "load_error": _AGENT_SECURITY_BENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_security_bench_available",
            "agent_security_bench_memory_add",
            "agent_security_bench_memory_search",
        ],
    }


__all__ = [
    "is_agent_security_bench_available",
    "agent_security_bench_memory_add",
    "agent_security_bench_memory_search",
    "agent_security_bench_get_info",
]

if _AGENT_SECURITY_BENCH_AVAILABLE:
    _logger.info("Agent Security Bench adapter configured")
else:
    _logger.debug("Agent Security Bench adapter not configured")
