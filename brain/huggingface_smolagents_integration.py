"""Hugging Face smolagents integration for OKTIMAS.

Lightweight agent framework from Hugging Face for building AI agents.

License: Apache-2.0 (compatible with OKTIMAS)
Original: https://github.com/huggingface/smolagents
"""

from __future__ import annotations

import logging
from typing import Any

_logger = logging.getLogger("oktimas.smolagents")

# Check if smolagents is available
try:
    from smolagents import CodeAgent, ToolCallingAgent, HfApiModel, LiteLLMModel
    from smolagents import Tool, tool
    _SMOLAGENTS_AVAILABLE = True
except Exception:
    _SMOLAGENTS_AVAILABLE = False
    CodeAgent = None
    ToolCallingAgent = None
    HfApiModel = None
    LiteLLMModel = None
    Tool = None
    tool = None


def is_smolagents_available() -> bool:
    """Check if smolagents is installed."""
    if not _SMOLAGENTS_AVAILABLE:
        _logger.warning("smolagents not installed. Run: pip install smolagents")
    return _SMOLAGENTS_AVAILABLE


def _check_available() -> bool:
    """Check if smolagents is installed."""
    return is_smolagents_available()


def smolagents_memory_add(text: str, namespace: str = "smolagents") -> str:
    """Add text to OKTIMAS memory layer under smolagents namespace."""
    try:
        from brain.memory_layer import mem_add
        return mem_add(text, namespace)
    except Exception as e:
        _logger.error(f"Failed to add memory: {e}")
        return f"Error: {e}"


def smolagents_memory_search(query: str, namespace: str = "smolagents", k: int = 3) -> list:
    """Search OKTIMAS memory layer for smolagents namespace."""
    try:
        from brain.memory_layer import mem_search
        return mem_search(query, namespace, k)
    except Exception as e:
        _logger.error(f"Failed to search memory: {e}")
        return []


def create_code_agent(
    model_id: str = "Qwen/Qwen2.5-Coder-32B-Instruct",
    tools: list[Any] | None = None,
    max_steps: int = 20,
    **kwargs,
) -> Any:
    """Create a CodeAgent that writes Python code to solve tasks.
    
    Args:
        model_id: Hugging Face model ID or LiteLLM model string
        tools: List of tools to provide to the agent
        max_steps: Maximum number of steps the agent can take
        **kwargs: Additional arguments passed to CodeAgent
    
    Returns:
        Configured CodeAgent instance
    """
    if not _check_available():
        raise ImportError("smolagents not available")
    
    # Choose model class based on model_id format
    if model_id.startswith("http") or "/" in model_id:
        model = HfApiModel(model_id=model_id)
    else:
        model = LiteLLMModel(model_id=model_id)
    
    return CodeAgent(
        model=model,
        tools=tools or [],
        max_steps=max_steps,
        **kwargs,
    )


def create_tool_calling_agent(
    model_id: str = "gpt-4o",
    tools: list[Any] | None = None,
    max_steps: int = 20,
    **kwargs,
) -> Any:
    """Create a ToolCallingAgent that uses function calling.
    
    Args:
        model_id: Model ID (OpenAI, Anthropic, etc. via LiteLLM)
        tools: List of tools to provide to the agent
        max_steps: Maximum number of steps the agent can take
        **kwargs: Additional arguments passed to ToolCallingAgent
    
    Returns:
        Configured ToolCallingAgent instance
    """
    if not _check_available():
        raise ImportError("smolagents not available")
    
    model = LiteLLMModel(model_id=model_id)
    
    return ToolCallingAgent(
        model=model,
        tools=tools or [],
        max_steps=max_steps,
        **kwargs,
    )


def create_custom_tool(
    name: str,
    description: str,
    func: Any,
    inputs: dict[str, Any] | None = None,
    output_type: str = "string",
) -> Any:
    """Create a custom tool for smolagents.
    
    Args:
        name: Tool name
        description: What the tool does
        func: Function to call
        inputs: Input schema (JSON schema format)
        output_type: Output type ("string", "number", "boolean", "object", "array")
    
    Returns:
        Configured Tool instance
    """
    if not _check_available():
        raise ImportError("smolagents not available")
    
    return Tool(
        name=name,
        description=description,
        func=func,
        inputs=inputs or {},
        output_type=output_type,
    )


def smolagents_get_info() -> dict[str, Any]:
    """Return integration info for discovery/registry."""
    return {
        "name": "Hugging Face smolagents",
        "repo": "https://github.com/huggingface/smolagents",
        "license": "Apache-2.0",
        "available": _SMOLAGENTS_AVAILABLE,
        "capabilities": [
            "create_code_agent",
            "create_tool_calling_agent",
            "create_custom_tool",
        ],
        "agent_types": ["CodeAgent", "ToolCallingAgent"],
        "model_support": ["Hugging Face Hub", "LiteLLM (OpenAI, Anthropic, etc.)"],
    }


__all__ = [
    "create_code_agent",
    "create_tool_calling_agent",
    "create_custom_tool",
    "smolagents_get_info",
]

_logger.info("Hugging Face smolagents integration loaded successfully")