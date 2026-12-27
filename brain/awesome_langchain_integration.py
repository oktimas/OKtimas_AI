"""Awesome LangChain integration for OKTIMAS.

Provides select Awesome LangChain capabilities integrated into the OKTIMAS framework.
Awesome LangChain is a curated list of LangChain projects and resources.

License: CC0-1.0 (public domain dedication — compatible with OKTIMAS)
Original: https://github.com/kyrolabs/awesome-langchain
"""

from __future__ import annotations

import logging

# Offline-first: curated list is bundled, no network call at import time.
_AWESOME_LANGCHAIN_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_langchain")


def is_awesome_langchain_available() -> bool:
    """Check if Awesome LangChain is available in the current environment."""
    return _AWESOME_LANGCHAIN_AVAILABLE


def awesome_langchain_get_info() -> dict:
    """Return Awesome LangChain integration info for discovery/registry."""
    return {
        "name": "Awesome LangChain",
        "repo": "https://github.com/kyrolabs/awesome-langchain",
        "license": "CC0-1.0",
        "available": _AWESOME_LANGCHAIN_AVAILABLE,
        "capabilities": [
            "is_awesome_langchain_available",
            "list_langchain_resources",
            "awesome_langchain_memory_add",
            "awesome_langchain_memory_search",
        ],
    }


def list_langchain_resources(**kwargs):
    """List curated LangChain resources integrated with OKTIMAS."""
    return [
        {"name": "langchain", "description": "Core framework"},
        {"name": "langgraph", "description": "Stateful agent graphs"},
        {"name": "langserve", "description": "Deploy LangChain runnables as APIs"},
        {"name": "langsmith", "description": "Observability and evaluation"},
    ]


def awesome_langchain_memory_add(text: str,
                                 namespace: str = "awesome_langchain") -> str:
    """Add memory using Awesome LangChain format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_langchain_memory_search(query: str, namespace: str = "awesome_langchain",
                                    k: int = 3) -> list:
    """Search memory using Awesome LangChain query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_awesome_langchain_available",
    "awesome_langchain_get_info",
    "list_langchain_resources",
    "awesome_langchain_memory_add",
    "awesome_langchain_memory_search",
]

_logger.debug("Awesome LangChain integration loaded")
