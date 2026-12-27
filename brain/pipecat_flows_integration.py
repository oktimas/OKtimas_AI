"""pipecat-ai/pipecat-flows integration for OKTIMAS.

pipecat-ai/pipecat-flows (unverified) [1064] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pipecat-ai/pipecat-flows

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PIPECAT_FLOWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIPECAT_FLOWS_ENDPOINT = _val
        break
_PIPECAT_FLOWS_AVAILABLE = bool(_PIPECAT_FLOWS_ENDPOINT)
_PIPECAT_FLOWS_IMPORT_ERROR = None if _PIPECAT_FLOWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pipecat-ai/pipecat-flows adapter"
)


_logger = logging.getLogger("oktimas.pipecat_flows")


def is_pipecat_flows_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIPECAT_FLOWS_AVAILABLE


def pipecat_flows_memory_add(text: str, namespace: str = "pipecat_flows") -> str:
    """Store a note in the OKTIMAS memory layer under the pipecat-ai/pipecat-flows namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pipecat_flows_memory_search(query: str, namespace: str = "pipecat_flows", k: int = 3) -> list:
    """Search OKTIMAS memory for pipecat-ai/pipecat-flows notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pipecat_flows_get_info() -> dict:
    """Return pipecat-ai/pipecat-flows integration info for discovery/registry."""
    return {
        "name": "pipecat-ai/pipecat-flows",
        "repo": "https://github.com/pipecat-ai/pipecat-flows",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIPECAT_FLOWS_AVAILABLE,
        "load_error": _PIPECAT_FLOWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pipecat_flows_available",
            "pipecat_flows_memory_add",
            "pipecat_flows_memory_search",
        ],
    }


__all__ = [
    "is_pipecat_flows_available",
    "pipecat_flows_memory_add",
    "pipecat_flows_memory_search",
    "pipecat_flows_get_info",
]

if _PIPECAT_FLOWS_AVAILABLE:
    _logger.info("pipecat-ai/pipecat-flows adapter configured")
else:
    _logger.debug("pipecat-ai/pipecat-flows adapter not configured")
