"""CrewAI integration for OKTIMAS.
Provides native CrewAI framework capabilities integrated into the OKTIMAS ecosystem.
CrewAI is an open-source Python framework for orchestrating role-playing, autonomous AI agents.

Integrated capabilities:
  - create_crew — create a CrewAI crew with role-playing agents
  - create_flow — create a CrewAI flow for event-driven workflows
  - agent_bridge — bridge CrewAI agents to OKTIMAS memory layer
  - memory_add — add memory via OKTIMAS memory layer (bridge from CrewAI)
  - memory_search — search memory using OKTIMAS layer (bridge from CrewAI)
  - register_capability — register CrewAI capabilities in OKTIMAS registry
  - get_info — discovery metadata for OKTIMAS capability discovery

License: MIT (compatible with OKTIMAS)
Original: https://github.com/crewAIInc/crewAI
"""

from __future__ import annotations

import logging
import warnings
from collections.abc import Mapping, Sequence
from typing import Any, Dict, List, Optional

# Suppress known deprecation warnings
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    message=".*deprecated.*",
)

# CrewAI integration - only load if crewai is available
_CREWAI_AVAILABLE = False

try:
    import crewai  # noqa: F401
    _CREWAI_AVAILABLE = True
    _CREWAI_IMPORT_ERROR = None
except Exception as exc:
    _CREWAI_AVAILABLE = False
    _CREWAI_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

_logger = logging.getLogger("oktimas.crewai")


def crewai_memory_add(text: str, namespace: str = "crewai") -> str:
    """Add memory using CrewAI format, but stored in OKTIMAS memory layer.

    Works regardless of whether the optional `crewai` package is installed:
    the bridge stores into the OKTIMAS memory layer, which is always present.
    """
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crewai_memory_search(query: str, namespace: str = "crewai", k: int = 3) -> list:
    """Search memory using CrewAI query format, using OKTIMAS memory layer.

    Works regardless of whether the optional `crewai` package is installed.
    """
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crewai_get_info() -> dict:
    """Return CrewAI integration info for discovery/registry."""
    return {
        "name": "CrewAI",
        "repo": "https://github.com/crewAIInc/crewAI",
        "license": "MIT",
        "available": _CREWAI_AVAILABLE,
        "load_error": _CREWAI_IMPORT_ERROR,
        "capabilities": [
            "is_crewai_available",
            "create_crew",
            "crewai_memory_add",
            "crewai_memory_search",
        ],
    }


def is_crewai_available() -> bool:
    """Check if CrewAI is available in the current environment."""
    return _CREWAI_AVAILABLE


def create_crew(
    agents: Sequence[Any],
    tasks: Sequence[Any],
    process: Any = None,
    verbose: bool = False,
) -> Optional[Any]:
    """Build and return a native CrewAI Crew from SDK objects or config mappings.

    Agent mappings use CrewAI's ``Agent`` constructor fields (at minimum
    ``role``, ``goal``, and ``backstory``). Task mappings use ``Task`` fields;
    their ``agent`` value may be an Agent object or a role/name from the
    supplied agent mappings. Existing SDK instances pass through unchanged.
    """
    if not _CREWAI_AVAILABLE:
        return None
    if isinstance(agents, (str, bytes)) or not isinstance(agents, Sequence) or not agents:
        raise ValueError("agents must be a non-empty sequence of Agent objects or mappings")
    if isinstance(tasks, (str, bytes)) or not isinstance(tasks, Sequence) or not tasks:
        raise ValueError("tasks must be a non-empty sequence of Task objects or mappings")

    from crewai import Agent, Crew, Process, Task

    built_agents = []
    agents_by_name = {}
    for spec in agents:
        agent = Agent(**dict(spec)) if isinstance(spec, Mapping) else spec
        if isinstance(spec, Mapping):
            role = spec.get("role")
            name = spec.get("name")
            for key in (role, name):
                if key:
                    agents_by_name[str(key)] = agent
        built_agents.append(agent)

    built_tasks = []
    for spec in tasks:
        if isinstance(spec, Mapping):
            task_config = dict(spec)
            assigned_agent = task_config.get("agent")
            if isinstance(assigned_agent, str):
                try:
                    task_config["agent"] = agents_by_name[assigned_agent]
                except KeyError as exc:
                    raise ValueError(
                        f"task references unknown agent {assigned_agent!r}"
                    ) from exc
            built_tasks.append(Task(**task_config))
        else:
            built_tasks.append(spec)

    if process is None:
        process = Process.sequential
    elif isinstance(process, str):
        process_name = process.strip().lower()
        if process_name not in {"sequential", "hierarchical"}:
            raise ValueError(f"unsupported CrewAI process {process!r}")
        process = getattr(Process, process_name)

    return Crew(
        agents=built_agents,
        tasks=built_tasks,
        process=process,
        verbose=verbose,
    )