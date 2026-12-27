"""NeMo Agent Toolkit integration for OKTIMAS.

NeMo Agent Toolkit (unverified) [321] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/NeMo-Agent-Toolkit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEMO_AGENT_TOOLKIT_URL',)
_NEMO_AGENT_TOOLKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEMO_AGENT_TOOLKIT_ENDPOINT = _val
        break
_NEMO_AGENT_TOOLKIT_AVAILABLE = bool(_NEMO_AGENT_TOOLKIT_ENDPOINT)
_NEMO_AGENT_TOOLKIT_IMPORT_ERROR = None if _NEMO_AGENT_TOOLKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NeMo Agent Toolkit adapter"
)


_logger = logging.getLogger("oktimas.nemo_agent_toolkit")


def is_nemo_agent_toolkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEMO_AGENT_TOOLKIT_AVAILABLE


def nemo_agent_toolkit_memory_add(text: str, namespace: str = "nemo_agent_toolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the NeMo Agent Toolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nemo_agent_toolkit_memory_search(query: str, namespace: str = "nemo_agent_toolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for NeMo Agent Toolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nemo_agent_toolkit_get_info() -> dict:
    """Return NeMo Agent Toolkit integration info for discovery/registry."""
    return {
        "name": "NeMo Agent Toolkit",
        "repo": "https://github.com/NVIDIA/NeMo-Agent-Toolkit",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEMO_AGENT_TOOLKIT_AVAILABLE,
        "load_error": _NEMO_AGENT_TOOLKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nemo_agent_toolkit_available",
            "nemo_agent_toolkit_memory_add",
            "nemo_agent_toolkit_memory_search",
        ],
    }


__all__ = [
    "is_nemo_agent_toolkit_available",
    "nemo_agent_toolkit_memory_add",
    "nemo_agent_toolkit_memory_search",
    "nemo_agent_toolkit_get_info",
]

if _NEMO_AGENT_TOOLKIT_AVAILABLE:
    _logger.info("NeMo Agent Toolkit adapter configured")
else:
    _logger.debug("NeMo Agent Toolkit adapter not configured")
