"""LangGraph integration for OKtimas — native orchestration framework support."""

from __future__ import annotations

import os
import warnings

_LANGGRAPH_AVAILABLE = False
try:
    import langgraph
    from langgraph.graph import StateGraph, END
    from langgraph.checkpoint.base import BaseCheckpointSaver
    from langgraph.prebuilt import ToolNode, tools_condition
    _LANGGRAPH_AVAILABLE = True
except Exception:
    _LANGGRAPH_AVAILABLE = False
    warnings.warn(
        "langgraph not installed. "
        "Install with: pip install langgraph"
    )

from brain import memory_layer as ml
from brain import empire_kernel as ek


def is_langgraph_available() -> bool:
    """Check if langgraph is available in the current environment."""
    return _LANGGRAPH_AVAILABLE


def get_langgraph_status() -> str:
    """Get status of langgraph integration."""
    if _LANGGRAPH_AVAILABLE:
        return "🟡 LangGraph available"
    return "⚪ LangGraph not installed"


class LangGraphIntegration:
    """Integration layer providing OKtimas-native access to langgraph."""

    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace
        self._graph = None
        self._checkpoint_saver = None
        self._initialized = False

        if not _LANGGRAPH_AVAILABLE:
            raise ImportError("langgraph is not installed")

    def create_graph(self, state_type=dict) -> StateGraph:
        """Create a StateGraph with the given state type."""
        graph = StateGraph(state_type)
        self._graph = graph
        return graph

    def add_node(self, name: str, func) -> None:
        """Add a node to the graph."""
        if self._graph is None:
            raise RuntimeError("Graph not created. Call create_graph first.")
        self._graph.add_node(name, func)

    def add_edge(self, from_node: str, to_node: str) -> None:
        """Add an edge between two graph nodes."""
        if self._graph is None:
            raise RuntimeError("Graph not created. Call create_graph first.")
        self._graph.add_edge(from_node, to_node)

    def set_entry_point(self, node_name: str) -> None:
        """Set the entry point for the graph."""
        if self._graph is None:
            raise RuntimeError("Graph not created. Call create_graph first.")
        self._graph.set_entry_point(node_name)

    def set_finish_point(self, node_name: str) -> None:
        """Set the finish point for the graph."""
        if self._graph is None:
            raise RuntimeError("Graph not created. Call create_graph first.")
        self._graph.set_finish_point(node_name)

    def compile(self):
        """Compile the graph for execution."""
        if self._graph is None:
            raise RuntimeError("Graph not created. Call create_graph first.")
        return self._graph.compile(checkpoint_saver=self._checkpoint_saver)

    def remember(self, text: str, metadata: dict | None = None) -> str:
        """Store information in langgraph memory with OKtimas namespace.

        Args:
            text: Text to remember
            metadata: Optional metadata dict

        Returns:
            Memory write confirmation
        """
        full_text = f"[langgraph] {text}"
        if metadata:
            full_text += f" [meta:{metadata}]"
        return ml.mem_add(full_text, ns=f"{self.namespace}:langgraph")

    def recall(self, query: str, k: int = 3) -> list[dict]:
        """Recall relevant memories from langgraph memory.

        Args:
            query: Search query
            k: Number of results to return

        Returns:
            List of memory dicts
        """
        text = ml.mem_search(query, ns=f"{self.namespace}:langgraph", k=k)
        rows = []
        for line in (text or "").splitlines():
            if line.strip().startswith("M-"):
                body = line.split(": ", 1)[-1]
                rows.append({"text": body})
        return rows

    def record_output(self, agent_label: str, task: str, output: str) -> None:
        """Record output for cross-agent recall (empire kernel compatible).

        Args:
            agent_label: Label of the agent
            task: Task description
            output: Output to record
        """
        if not output or not output.strip():
            return
        summary = f"[langgraph] {agent_label} on '{task[:80]}': {output[:300]}"
        ek.record_output(agent_label, task, summary)


_integration: LangGraphIntegration | None = None


def get_integration() -> LangGraphIntegration:
    """Get or create the global langgraph integration instance.

    Returns:
        LangGraphIntegration instance
    """
    global _integration
    if _integration is None:
        _integration = LangGraphIntegration()
    return _integration


def langgraph_node(name: str):
    """Decorator to mark a function as a langgraph node compatible with OKtimas.

    Usage:
        @langgraph_node("my_node")
        def my_node(state):
            return {"key": value}
    """
    def decorator(func):
        func._oktimas_langgraph_node = name
        return func
    return decorator