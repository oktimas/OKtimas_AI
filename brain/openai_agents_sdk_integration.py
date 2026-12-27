"""Compatibility API delegating to the canonical OpenAI Agents adapter."""
from __future__ import annotations

from brain import openai_agents_integration as _integration


def is_openai_agents_sdk_available() -> bool:
    return _integration.is_available()


def create_agent(name, instructions, model="gpt-4o-mini", **kwargs):
    """Create an SDK agent using the canonical integration."""
    return _integration.make_agent(
        name=name,
        instructions=instructions,
        model=model,
        **kwargs,
    )


def openai_agents_sdk_memory_add(text: str, namespace: str = "openai_agents_sdk") -> str:
    return _integration.openai_agents_memory_add(text, namespace)


def openai_agents_sdk_memory_search(
    query: str, namespace: str = "openai_agents_sdk", k: int = 3
) -> list:
    return _integration.openai_agents_memory_search(query, namespace, k)


def openai_agents_sdk_get_info() -> dict:
    info = _integration.openai_agents_get_info().copy()
    info["name"] = "OpenAI Agents SDK"
    info["url"] = info["repo"]
    info["functions"] = [
        "create_agent",
        "openai_agents_sdk_memory_add",
        "openai_agents_sdk_memory_search",
    ]
    return info


__all__ = [
    "is_openai_agents_sdk_available",
    "create_agent",
    "openai_agents_sdk_memory_add",
    "openai_agents_sdk_memory_search",
    "openai_agents_sdk_get_info",
]
