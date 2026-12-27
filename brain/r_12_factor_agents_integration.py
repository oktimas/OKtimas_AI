"""12-factor-agents integration for OKTIMAS.

12-factor-agents (unverified) [1437] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/humanlayer/12-factor-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_R_12_FACTOR_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_12_FACTOR_AGENTS_ENDPOINT = _val
        break
_R_12_FACTOR_AGENTS_AVAILABLE = bool(_R_12_FACTOR_AGENTS_ENDPOINT)
_R_12_FACTOR_AGENTS_IMPORT_ERROR = None if _R_12_FACTOR_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the 12-factor-agents adapter"
)


_logger = logging.getLogger("oktimas.r_12_factor_agents")


def is_r_12_factor_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_12_FACTOR_AGENTS_AVAILABLE


def r_12_factor_agents_memory_add(text: str, namespace: str = "r_12_factor_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the 12-factor-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_12_factor_agents_memory_search(query: str, namespace: str = "r_12_factor_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for 12-factor-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_12_factor_agents_get_info() -> dict:
    """Return 12-factor-agents integration info for discovery/registry."""
    return {
        "name": "12-factor-agents",
        "repo": "https://github.com/humanlayer/12-factor-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _R_12_FACTOR_AGENTS_AVAILABLE,
        "load_error": _R_12_FACTOR_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_12_factor_agents_available",
            "r_12_factor_agents_memory_add",
            "r_12_factor_agents_memory_search",
        ],
    }


__all__ = [
    "is_r_12_factor_agents_available",
    "r_12_factor_agents_memory_add",
    "r_12_factor_agents_memory_search",
    "r_12_factor_agents_get_info",
]

if _R_12_FACTOR_AGENTS_AVAILABLE:
    _logger.info("12-factor-agents adapter configured")
else:
    _logger.debug("12-factor-agents adapter not configured")
