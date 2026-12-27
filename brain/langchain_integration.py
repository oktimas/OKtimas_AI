"""LangChain integration for OKTIMAS.

Provides select LangChain capabilities integrated into the OKTIMAS framework.
LangChain is a framework for developing applications powered by language models.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/langchain-ai/langchain
"""

from __future__ import annotations

import logging
import warnings

# LangChain integration - only load if langchain is available
_LANGCHAIN_AVAILABLE = False

try:
    import langchain
    _LANGCHAIN_AVAILABLE = True
except Exception:
    _LANGCHAIN_AVAILABLE = False

if _LANGCHAIN_AVAILABLE:
    # Suppress LangChain beta warnings within OKTIMAS context
    warnings.filterwarnings(
        "ignore",
        category=UserWarning,
        message=".*LangChainBetaWarning.*",
    )

_logger = logging.getLogger("oktimas.langchain")


def is_langchain_available() -> bool:
    """Check if LangChain is available in the current environment."""
    return _LANGCHAIN_AVAILABLE


def create_conversation_chain(llm, prompt, **kwargs):
    """Create a LangChain conversation chain using LCEL or legacy LLMChain.

    LangChain 1.x uses LCEL; older releases fall back to ``LLMChain``.
    """
    if not _LANGCHAIN_AVAILABLE:
        return None
    try:
        from langchain_core.output_parsers import StrOutputParser
        from langchain_core.prompts import PromptTemplate
    except Exception:
        try:
            from langchain.chains import LLMChain
            from langchain.prompts import PromptTemplate
        except Exception:
            return None
        prompt_template = (
            prompt if hasattr(prompt, "format_prompt")
            else PromptTemplate.from_template(prompt)
        )
        return LLMChain(llm=llm, prompt=prompt_template, **kwargs)
    return PromptTemplate.from_template(prompt) | llm | StrOutputParser()


def create_agent(llm, tools, agent_type="zero-shot-react-description", **kwargs):
    """Create a LangChain agent integrated with OKTIMAS.

    Uses the LangChain >=1.x ``create_agent`` factory when available and
    falls back to the legacy ``initialize_agent`` builder otherwise.
    """
    if not _LANGCHAIN_AVAILABLE:
        return None
    task = str(kwargs.pop("task", "") or "").strip()
    context = okta_prefix(task) if task else ""

    try:
        from langchain.agents import create_agent
    except Exception:
        try:
            from langchain.agents import initialize_agent
        except Exception:
            return None
        agent_kwargs = dict(kwargs.pop("agent_kwargs", {}) or {})
        system_prompt = kwargs.pop("system_prompt", None)
        if system_prompt is not None and not isinstance(system_prompt, str):
            raise TypeError("system_prompt must be a string for legacy LangChain agents.")
        existing_prefix = agent_kwargs.get("prefix")
        if existing_prefix is not None and not isinstance(existing_prefix, str):
            raise TypeError("agent_kwargs['prefix'] must be a string.")
        prompt_parts = [
            part for part in (existing_prefix, system_prompt, context)
            if isinstance(part, str) and part.strip()
        ]
        if prompt_parts:
            agent_kwargs["prefix"] = "\n\n".join(prompt_parts)
        return initialize_agent(
            tools, agent_type, llm=llm, agent_kwargs=agent_kwargs, **kwargs
        )
    if context:
        system_prompt = kwargs.get("system_prompt")
        if system_prompt is not None and not isinstance(system_prompt, str):
            raise TypeError("system_prompt must be a string when using OKTIMAS memory.")
        kwargs["system_prompt"] = (
            f"{system_prompt}\n\n{context}" if system_prompt else context
        )
    return create_agent(llm, tools=tools, **kwargs)


def okta_prefix(task: str = "") -> str:
    """Get the OKTIMAS prompt prefix for LangChain agents."""
    task = str(task or "").strip()
    if not task:
        return ""
    from brain.empire_kernel import agent_context
    return agent_context("langchain", task)


def langchain_memory_add(text: str, namespace: str = "langchain") -> str:
    """Add memory using LangChain format, but stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def langchain_memory_search(query: str, namespace: str = "langchain", k: int = 3) -> list:
    """Search memory using LangChain query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def langchain_get_info() -> dict:
    """Return LangChain integration info for discovery/registry."""
    return {
        "name": "LangChain",
        "repo": "https://github.com/langchain-ai/langchain",
        "license": "MIT",
        "available": _LANGCHAIN_AVAILABLE,
        "version": getattr(langchain, "__version__", "unknown") if _LANGCHAIN_AVAILABLE else None,
        "capabilities": [
            "is_langchain_available",
            "create_conversation_chain",
            "create_agent",
            "langchain_memory_add",
            "langchain_memory_search",
        ],
    }


# Export key symbols for easy importing
__all__ = [
    "is_langchain_available",
    "create_conversation_chain",
    "create_agent",
    "okta_prefix",
    "langchain_memory_add",
    "langchain_memory_search",
    "langchain_get_info",
]

# Log integration status
if _LANGCHAIN_AVAILABLE:
    _logger.info("LangChain integration loaded successfully")
else:
    _logger.debug("LangChain not available - integration will be no-op")
