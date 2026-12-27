"""boss-agent-cli integration for OKTIMAS.

boss-agent-cli (MIT) [25] — optional Python package bridge with OKTIMAS memory.
https://github.com/can4hou6joeng4/boss-agent-cli

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BOSS_AGENT_CLI_I_AVAILABLE = False
_BOSS_AGENT_CLI_I_IMPORT_ERROR = None
try:
    import boss_agent_cli  # type: ignore
    _BOSS_AGENT_CLI_I_AVAILABLE = True
    _BOSS_AGENT_CLI_I_IMPORT_ERROR = None
except BaseException as exc:
    _BOSS_AGENT_CLI_I_AVAILABLE = False
    _BOSS_AGENT_CLI_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.boss_agent_cli_i")
_ENV_REQUIRED = ('BOSS_AGENT_CLI_I_URL',)


def is_boss_agent_cli_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BOSS_AGENT_CLI_I_AVAILABLE


def boss_agent_cli_i_memory_add(text: str, namespace: str = "boss_agent_cli_i") -> str:
    """Store a note in the OKTIMAS memory layer under the boss-agent-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def boss_agent_cli_i_memory_search(query: str, namespace: str = "boss_agent_cli_i", k: int = 3) -> list:
    """Search OKTIMAS memory for boss-agent-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def boss_agent_cli_i_get_info() -> dict:
    """Return boss-agent-cli integration info for discovery/registry."""
    info = {
        "name": "boss-agent-cli",
        "repo": "https://github.com/can4hou6joeng4/boss-agent-cli",
        "license": "MIT",
        "package": "boss-agent-cli",
        "available": _BOSS_AGENT_CLI_I_AVAILABLE,
        "load_error": _BOSS_AGENT_CLI_I_IMPORT_ERROR,
        "capabilities": [
            "is_boss_agent_cli_i_available",
            "boss_agent_cli_i_memory_add",
            "boss_agent_cli_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_boss_agent_cli_i_available",
    "boss_agent_cli_i_memory_add",
    "boss_agent_cli_i_memory_search",
    "boss_agent_cli_i_get_info",
]

if _BOSS_AGENT_CLI_I_AVAILABLE:
    _logger.info("boss-agent-cli integration loaded")
else:
    _logger.debug("boss-agent-cli not available - no-op bridge")
