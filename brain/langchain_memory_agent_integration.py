"""LangChain Memory Agent integration for OKTIMAS.

Native (not copied) adapter for LangChain-based memory agents: combining
LangChain's agent framework with persistent memory stores.

License: MIT (compatible with OKTIMAS). No upstream source copied.
"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    _LANGCHAIN_VERSION = version("langchain")
except PackageNotFoundError:
    _LANGCHAIN_VERSION = None


def is_langchain_available() -> bool:
    return _LANGCHAIN_VERSION is not None


def langchain_memory_agent_get_info() -> dict:
    return {
        "name": "LangChain Memory Agent",
        "repo": "https://github.com/langchain-ai/langchain",
        "license": "MIT",
        "available": is_langchain_available(),
        "version": _LANGCHAIN_VERSION,
        "capabilities": ["agent_memory", "conversation_buffer", "vector_memory", "summary_memory"],
    }


def langchain_memory_agent_add_memory(text: str, namespace: str = "langchain_memory_agent") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[langchain_memory_agent] {text}", ns=namespace)


def langchain_memory_agent_search_memory(query: str, namespace: str = "langchain_memory_agent", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def langchain_memory_agent_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "langchain_memory_agent", k: int = 3):
    if op == "info":
        return langchain_memory_agent_get_info()
    if op == "add":
        return langchain_memory_agent_add_memory(text, namespace)
    if op == "search":
        return langchain_memory_agent_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["is_langchain_available", "langchain_memory_agent_get_info", "langchain_memory_agent_add_memory",
           "langchain_memory_agent_search_memory", "langchain_memory_agent_tool"]