"""LangGraph integration for OKTIMAS.

Provides native LangGraph capabilities integrated into the OKTIMAS framework.
LangGraph is LangChain's framework for building stateful, multi-actor
applications with cyclic graphs.

Integrated capabilities:
  - create_state_graph / add_langgraph_edge — custom state machines
  - langgraph_workflow_run — run a compiled graph inside OKTIMAS
  - langgraph_create_react_agent — LLM-powered agent with tool use
  - langgraph_tool_node — native tool execution node
  - langgraph_interrupt_approval — human-in-the-loop approval interrupt
  - langgraph_memory_add / langgraph_memory_search — OKTIMAS memory bridge
  - langgraph_register_capability — register in OKTIMAS capability registry
  - langgraph_get_info — discovery metadata

License: MIT (compatible with OKTIMAS)
Original: https://github.com/langchain-ai/langgraph
"""

from __future__ import annotations

import inspect
import logging
import os
import uuid
import warnings
from typing import Any, Callable, Dict, List, Optional, Tuple

# LangGraph v1.x deprecates create_react_agent in favour of langchain.agents,
# but it still works and OKTIMAS depends on it. Suppress the noisy warning.
warnings.filterwarnings(
    "ignore",
    category=DeprecationWarning,
    message=".*create_react_agent.*",
)

# LangGraph integration - only load if langgraph is available
_LANGGRAPH_AVAILABLE = False

try:
    import langgraph  # noqa: F401
    _LANGGRAPH_AVAILABLE = True
except Exception:
    _LANGGRAPH_AVAILABLE = False

_logger = logging.getLogger("oktimas.langgraph")


def is_langgraph_available() -> bool:
    """Check if LangGraph is available in the current environment."""
    return _LANGGRAPH_AVAILABLE


def create_state_graph(nodes, edges, entry_point="__start__"):
    """Create a LangGraph state graph integrated with OKTIMAS.

    Args:
        nodes: Dict of node functions {name: func}
        edges: List of edge tuples {(source, target)}
        entry_point: The entry point node name

    Returns:
        Compiled graph state object or None if LangGraph not available
    """
    if not _LANGGRAPH_AVAILABLE:
        return None

    from langgraph.graph import StateGraph, START
    from langgraph.checkpoint.memory import MemorySaver

    try:
        workflow = StateGraph(dict)

        # Add nodes
        for node_name, node_func in nodes.items():
            workflow.add_node(node_name, node_func)

        # Add edges
        edges = list(edges)
        for source, target in edges:
            workflow.add_edge(source, target)

        start_edges = [source for source, _ in edges if source == START]
        if entry_point == START:
            if not start_edges:
                if not nodes:
                    raise ValueError("A graph requires at least one node.")
                workflow.set_entry_point(next(iter(nodes)))
        else:
            if start_edges:
                raise ValueError(
                    "Specify either a START edge or entry_point, not both."
                )
            workflow.set_entry_point(entry_point)

        # Compile with memory saver
        memory = MemorySaver()
        app = workflow.compile(checkpointer=memory)

        return app
    except Exception as e:
        _logger.error(f"Error creating LangGraph: {e}")
        return None


def add_langgraph_edge(graph, source: str, target: str):
    """Add an edge to an existing LangGraph."""
    if not _LANGGRAPH_AVAILABLE or graph is None:
        return None
    try:
        graph.add_edge(source, target)
        return graph
    except Exception:
        return None


def langgraph_memory_add(text: str, namespace: str = "langgraph") -> str:
    """Add memory using LangGraph format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langgraph_memory_search(query: str, namespace: str = "langgraph", k: int = 3) -> list:
    """Search memory using LangGraph query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langgraph_workflow_run(state: dict, nodes: dict, edges: list,
                           entry_point: str = "__start__") -> dict:
    """Run a complete LangGraph workflow natively inside OKTIMAS.

    Builds a StateGraph from ``nodes``/``edges``, compiles it with an
    in-memory checkpointer, and invokes it with ``state``. Returns the final
    state dict, or the input state unchanged if LangGraph is unavailable.

    Args:
        state: Initial state dict passed to the graph.
        nodes: Dict of {node_name: node_function}.
        edges: List of (source, target) edge tuples.
        entry_point: Entry node name.

    Returns:
        Final state dict after graph execution.
    """
    if not _LANGGRAPH_AVAILABLE:
        return state
    app = create_state_graph(nodes, edges, entry_point)
    if app is None:
        return state
    try:
        result = app.invoke(
            state,
            {"configurable": {"thread_id": uuid.uuid4().hex}},
        )
        return result if isinstance(result, dict) else state
    except Exception as e:
        _logger.error(f"LangGraph workflow run failed: {e}")
        return state


# ---------------------------------------------------------------------------
# New native capabilities
# ---------------------------------------------------------------------------

def langgraph_create_react_agent(model, tools: list,
                                 checkpointer: Optional[Any] = None,
                                 state_modifier: Optional[str] = None):
    """Create a LangGraph ReAct agent natively inside OKTIMAS.

    Wraps ``langgraph.prebuilt.create_react_agent`` so OKTIMAS can run an
    LLM-powered agent that calls OKTIMAS tools through LangGraph's
    ``ToolNode``.

    Args:
        model: LLM model (LangChain-compatible or LangGraph-compatible).
        tools: List of tool callables or LangChain tool objects.
        checkpointer: Optional checkpointer for durable state (e.g. SqliteSaver).
        state_modifier: Optional system prompt / state modifier string.

    Returns:
        Compiled ReAct agent graph or None if LangGraph unavailable.
    """
    if not _LANGGRAPH_AVAILABLE:
        return None
    from langgraph.prebuilt import create_react_agent
    try:
        parameters = inspect.signature(create_react_agent).parameters
        agent_kwargs = {
            "model": model,
            "tools": tools,
            "checkpointer": checkpointer,
        }
        if state_modifier is not None:
            if "prompt" in parameters:
                agent_kwargs["prompt"] = state_modifier
            elif "state_modifier" in parameters:
                agent_kwargs["state_modifier"] = state_modifier
            elif any(
                parameter.kind == inspect.Parameter.VAR_KEYWORD
                for parameter in parameters.values()
            ):
                agent_kwargs["prompt"] = state_modifier
            else:
                raise TypeError(
                    "Installed LangGraph create_react_agent has no supported "
                    "system-prompt parameter."
                )
        agent = create_react_agent(**agent_kwargs)
        _logger.info("LangGraph ReAct agent created successfully")
        return agent
    except Exception as e:
        _logger.error(f"Failed to create LangGraph ReAct agent: {e}")
        return None


def langgraph_tool_node(tools: list):
    """Build a LangGraph ToolNode for native tool execution inside OKTIMAS.

    Args:
        tools: List of tool callables or LangChain tool objects.

    Returns:
        ToolNode instance or None if unavailable.
    """
    if not _LANGGRAPH_AVAILABLE:
        return None
    from langgraph.prebuilt import ToolNode
    try:
        return ToolNode(tools)
    except Exception as e:
        _logger.error(f"Failed to create LangGraph ToolNode: {e}")
        return None


def langgraph_interrupt_approval(contract_id: str, step: str,
                                 step_number: int,
                                 prompt: str | None = None) -> dict:
    """Pause a LangGraph graph for human-in-the-loop approval.

    Wraps LangGraph's ``interrupt()`` so OKTIMAS contracts can request
    user approval before executing a step. Returns the resume command
    dictionary the caller should pass back via ``Command(resume=...)``.

    Args:
        contract_id: OKTIMAS contract identifier.
        step: Description of the step awaiting approval.
        step_number: Step number in the contract plan.
        prompt: Optional custom prompt shown to the user.

    Returns:
        Dict with ``approved`` (bool), ``reason`` (str), and ``evidence`` (str).
    """
    if not _LANGGRAPH_AVAILABLE:
        return {"approved": False, "reason": "LangGraph unavailable", "evidence": ""}

    from langgraph.types import interrupt
    try:
        decision = interrupt({
            "kind": "contract_step_approval",
            "contract_id": contract_id,
            "step_number": step_number,
            "step": step,
            "prompt": prompt or f"Approve step #{step_number}: {step}?",
        })
        if not isinstance(decision, dict):
            return {"approved": False, "reason": "Invalid decision format", "evidence": ""}
        return {
            "approved": bool(decision.get("approved", False)),
            "reason": str(decision.get("reason", ""))[:500],
            "evidence": str(decision.get("evidence", ""))[:1000],
        }
    except Exception as e:
        _logger.error(f"LangGraph interrupt approval failed: {e}")
        return {"approved": False, "reason": str(e), "evidence": ""}


def langgraph_sqlite_checkpointer(db_path: str | None = None):
    """Create a durable SQLite checkpointer for LangGraph state persistence.

    Args:
        db_path: Path to the SQLite database file. Defaults to
            ``brain/langgraph_checkpoints.sqlite3``.

    Returns:
        SqliteSaver instance or None if unavailable.
    """
    if not _LANGGRAPH_AVAILABLE:
        return None
    from langgraph.checkpoint.sqlite import SqliteSaver
    if db_path is None:
        db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "langgraph_checkpoints.sqlite3")
    try:
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        return SqliteSaver.from_conn_string(db_path)
    except Exception as e:
        _logger.error(f"Failed to create LangGraph SQLite checkpointer: {e}")
        return None


def langgraph_register_capability(capability_name: str,
                                  module_key: str = "cognition") -> str:
    """Register a LangGraph capability in OKTIMAS capability registry.

    Args:
        capability_name: Human-readable capability name.
        module_key: Registry module key (default: "cognition").

    Returns:
        Status message from the registry.
    """
    try:
        from brain.capability_registry import capability_registry
        return capability_registry.add_capability(
            module_key, capability_name, source="langgraph"
        )
    except Exception as e:
        _logger.error(f"Failed to register LangGraph capability: {e}")
        return f"Registration failed: {e}"


def langgraph_get_info() -> dict:
    """Return LangGraph integration info for discovery/registry."""
    return {
        "name": "LangGraph",
        "repo": "https://github.com/langchain-ai/langgraph",
        "license": "MIT",
        "available": _LANGGRAPH_AVAILABLE,
        "version": getattr(langgraph, "__version__", "unknown") if _LANGGRAPH_AVAILABLE else None,
        "capabilities": [
            "create_state_graph",
            "add_langgraph_edge",
            "langgraph_memory_add",
            "langgraph_memory_search",
            "langgraph_workflow_run",
            "langgraph_create_react_agent",
            "langgraph_tool_node",
            "langgraph_interrupt_approval",
            "langgraph_sqlite_checkpointer",
            "langgraph_register_capability",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_langgraph_available",
    "create_state_graph",
    "add_langgraph_edge",
    "langgraph_memory_add",
    "langgraph_memory_search",
    "langgraph_workflow_run",
    "langgraph_create_react_agent",
    "langgraph_tool_node",
    "langgraph_interrupt_approval",
    "langgraph_sqlite_checkpointer",
    "langgraph_register_capability",
    "langgraph_get_info",
]

# Log integration status
if _LANGGRAPH_AVAILABLE:
    _logger.info("LangGraph integration loaded successfully")
else:
    _logger.debug("LangGraph not available - integration will be no-op")
