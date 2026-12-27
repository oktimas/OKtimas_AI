"""agent-task-planning integration for OKTIMAS.

agent-task-planning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PDATaskForce/agent-task-planning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_TASK_PLANNING_URL',)
_AGENT_TASK_PLANNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_TASK_PLANNING_ENDPOINT = _val
        break
_AGENT_TASK_PLANNING_AVAILABLE = bool(_AGENT_TASK_PLANNING_ENDPOINT)
_AGENT_TASK_PLANNING_IMPORT_ERROR = None if _AGENT_TASK_PLANNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-task-planning adapter"
)


_logger = logging.getLogger("oktimas.agent_task_planning")


def is_agent_task_planning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_TASK_PLANNING_AVAILABLE


def agent_task_planning_memory_add(text: str, namespace: str = "agent_task_planning") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-task-planning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_task_planning_memory_search(query: str, namespace: str = "agent_task_planning", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-task-planning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_task_planning_get_info() -> dict:
    """Return agent-task-planning integration info for discovery/registry."""
    return {
        "name": "agent-task-planning",
        "repo": "https://github.com/PDATaskForce/agent-task-planning",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_TASK_PLANNING_AVAILABLE,
        "load_error": _AGENT_TASK_PLANNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_task_planning_available",
            "agent_task_planning_memory_add",
            "agent_task_planning_memory_search",
        ],
    }


__all__ = [
    "is_agent_task_planning_available",
    "agent_task_planning_memory_add",
    "agent_task_planning_memory_search",
    "agent_task_planning_get_info",
]

if _AGENT_TASK_PLANNING_AVAILABLE:
    _logger.info("agent-task-planning adapter configured")
else:
    _logger.debug("agent-task-planning adapter not configured")
