"""Agno (formerly Phidata) integration for OKTIMAS.

Full-stack framework for building AI agents with memory, knowledge, and tools.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/agno-agi/agno
"""

from __future__ import annotations

import logging
from typing import Any

_logger = logging.getLogger("oktimas.agno")

# Check if agno is available
try:
    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    from agno.models.anthropic import AnthropicChat
    from agno.models.google import Gemini
    from agno.tools import Tool
    from agno.memory import Memory
    from agno.knowledge import Knowledge
    from agno.vectordb import PgVector, ChromaDB, Qdrant
    _AGNO_AVAILABLE = True
except Exception:
    _AGNO_AVAILABLE = False
    Agent = None
    OpenAIChat = None
    AnthropicChat = None
    Gemini = None
    Tool = None
    Memory = None
    Knowledge = None
    PgVector = None
    ChromaDB = None
    Qdrant = None

def is_agno_available() -> bool:
    """Check if agno is installed."""
    if not _AGNO_AVAILABLE:
        _logger.warning("agno not installed. Run: pip install agno")
    return _AGNO_AVAILABLE


def _check_available() -> bool:
    """Check if agno is installed."""
    return is_agno_available()


def agno_memory_add(text: str, namespace: str = "agno") -> str:
    """Add text to OKTIMAS memory layer under agno namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_add(text, ns=namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def agno_memory_search(query: str, namespace: str = "agno", k: int = 3) -> list:
    """Search OKTIMAS memory layer for agno namespace."""
    try:
        from brain import memory_layer as ml
        return ml.mem_search(query, ns=namespace, k=k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


def create_agent(
    name: str,
    model: str = "gpt-4o",
    provider: str = "openai",
    instructions: list[str] | None = None,
    tools: list[Any] | None = None,
    memory: bool = True,
    knowledge: bool = False,
    **kwargs,
) -> Any:
    """Create an Agno agent with memory and tools.
    
    Args:
        name: Agent name
        model: Model identifier
        provider: Model provider ("openai", "anthropic", "google")
        instructions: List of instructions for the agent
        tools: List of tools to provide
        memory: Enable memory
        knowledge: Enable knowledge base
        **kwargs: Additional arguments
    
    Returns:
        Configured Agent instance
    """
    if not _check_available():
        return None
    
    # Select model based on provider
    if provider == "openai":
        model_instance = OpenAIChat(id=model)
    elif provider == "anthropic":
        model_instance = AnthropicChat(id=model)
    elif provider == "google":
        model_instance = Gemini(id=model)
    else:
        model_instance = OpenAIChat(id=model)
    
    return Agent(
        name=name,
        model=model_instance,
        instructions=instructions or [],
        tools=tools or [],
        memory=memory,
        knowledge=knowledge,
        **kwargs,
    )


def create_memory(db_url: str | None = None) -> Any:
    """Create a Memory instance for agent memory.
    
    Args:
        db_url: Database URL for persistent memory
    
    Returns:
        Memory instance
    """
    if not _check_available():
        raise ImportError("agno not available")
    
    if db_url:
        return Memory(db_url=db_url)
    return Memory()


def create_knowledge_base(
    vector_db: str = "chroma",
    db_url: str | None = None,
    **kwargs,
) -> Any:
    """Create a Knowledge base with vector database.
    
    Args:
        vector_db: Vector database type ("chroma", "qdrant", "pgvector")
        db_url: Database connection URL
        **kwargs: Additional arguments
    
    Returns:
        Knowledge instance
    """
    if not _check_available():
        raise ImportError("agno not available")
    
    if vector_db == "chroma":
        vectordb = ChromaDB(collection="agno_knowledge", path=db_url or "./chroma_db")
    elif vector_db == "qdrant":
        vectordb = Qdrant(collection="agno_knowledge", url=db_url or "http://localhost:6333")
    elif vector_db == "pgvector":
        vectordb = PgVector(table_name="agno_knowledge", db_url=db_url or "postgresql://postgres:postgres@localhost:5432/agno")
    else:
        vectordb = ChromaDB(collection="agno_knowledge", path="./chroma_db")
    
    return Knowledge(vector_db=vectordb, **kwargs)


def create_custom_tool(
    name: str,
    description: str,
    func: Any,
    parameters: dict[str, Any] | None = None,
) -> Any:
    """Create a custom tool for Agno agents.
    
    Args:
        name: Tool name
        description: Tool description
        func: Function to execute
        parameters: JSON schema for parameters
    
    Returns:
        Tool instance
    """
    if not _check_available():
        raise ImportError("agno not available")
    
    return Tool(
        name=name,
        description=description,
        func=func,
        parameters=parameters or {},
    )


def agno_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "Agno",
        "repo": "https://github.com/agno-agi/agno",
        "license": "MIT",
        "available": _AGNO_AVAILABLE,
        "capabilities": [
            "is_agno_available",
            "create_agent",
            "create_memory",
            "create_knowledge_base",
            "create_custom_tool",
            "agno_memory_add",
            "agno_memory_search",
        ],
        "model_providers": ["OpenAI", "Anthropic", "Google Gemini", "Groq", "Together", "Ollama"],
        "vector_dbs": ["ChromaDB", "Qdrant", "PgVector", "Pinecone", "Weaviate", "Milvus"],
        "features": ["memory", "knowledge", "tools", "teams", "workflows", "monitoring"],
    }


__all__ = [
    "create_agent",
    "create_memory",
    "create_knowledge_base",
    "create_custom_tool",
    "agno_get_info",
]

_logger.info("Agno integration loaded successfully")