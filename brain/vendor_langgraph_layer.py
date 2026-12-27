# File: brain/vendor_langgraph_layer.py
"""LangGraph integration layer (Repo #1 of deep-integration phase).

Vendor source: vendor/langgraph (MIT License, (c) LangChain Inc.)
Upstream: https://github.com/langchain-ai/langgraph

This layer lets OKtimas detect and use the vendored LangGraph source for
building stateful, multi-actor agent graphs. If langgraph is importable
(installed or vendored path added), live graph building is available;
otherwise the layer reports gracefully and OKtimas falls back to its own
agent orchestration.
"""
from __future__ import annotations

import os
import sys

_VENDOR_ROOT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "vendor", "langgraph", "libs", "langgraph",
)


def _ensure_vendor_path() -> None:
    if os.path.isdir(os.path.join(_VENDOR_ROOT, "langgraph")):
        if _VENDOR_ROOT not in sys.path:
            sys.path.insert(0, _VENDOR_ROOT)


_ensure_vendor_path()

try:
    from langgraph.graph import StateGraph, END  # noqa: F401
    _LANGGRAPH_AVAILABLE = True
except Exception:
    _LANGGRAPH_AVAILABLE = False


def is_langgraph_available() -> bool:
    return _LANGGRAPH_AVAILABLE


def get_langgraph_status() -> str:
    return "🟢 LangGraph live" if _LANGGRAPH_AVAILABLE else "⚪ LangGraph vendored but not importable"


def build_simple_agent_graph(node_fn):
    """Build a minimal single-node StateGraph.

    node_fn: callable(state: dict) -> dict (state updates).
    Returns a compiled runnable graph, or None if langgraph unavailable.
    """
    if not _LANGGRAPH_AVAILABLE:
        return None
    from typing import TypedDict
    from langgraph.graph import StateGraph, END

    class _State(TypedDict, total=False):
        input: str
        output: str
        steps: int

    graph = StateGraph(_State)
    graph.add_node("agent", lambda state: node_fn(dict(state)))
    graph.set_entry_point("agent")
    graph.add_edge("agent", END)
    return graph.compile()


def run_simple_agent(prompt: str) -> dict:
    """Convenience: run a one-node graph that echoes/processes a prompt."""
    graph = build_simple_agent_graph(
        lambda state: {"output": f"oktimas-graph: {state.get('input','')}", "steps": 1}
    )
    if graph is None:
        return {"status": "unavailable", "reason": get_langgraph_status()}
    try:
        result = graph.invoke({"input": prompt})
        return {"status": "success", "result": result}
    except Exception as exc:  # never crash the agent
        return {"status": "error", "error": str(exc)[:200]}
