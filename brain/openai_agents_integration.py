"""OpenAI Agents SDK integration for OKTIMAS.

Wraps the openai-agents SDK so OKTIMAS can define agents/tools and run them
with any backend. The SDK's default tracing is disabled here (local-first
privacy rule) and no API key is required to import or use the primitives.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/openai/openai-agents-python
"""
from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any

_AGENTS_AVAILABLE = False
_AGENTS_IMPORT_ERROR: str | None = None
try:
    import agents  # openai-agents SDK
    _AGENTS_AVAILABLE = True
except Exception as exc:
    agents = None
    _AGENTS_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

_logger = logging.getLogger("oktimas.openai_agents")


def _require_agents():
    if not _AGENTS_AVAILABLE or agents is None:
        detail = f" ({_AGENTS_IMPORT_ERROR})" if _AGENTS_IMPORT_ERROR else ""
        raise RuntimeError(f"OpenAI Agents SDK is unavailable{detail}")
    return agents


def _require_approval(approved: bool) -> None:
    if not approved:
        raise PermissionError(
            "OpenAI Agents runs make external model-provider requests; "
            "call again with approved=True only after the user approves."
        )


def _build_run_config(run_config: Any = None):
    from agents.run import RunConfig

    if run_config is None:
        return RunConfig(tracing_disabled=True)
    if isinstance(run_config, Mapping):
        options = dict(run_config)
        options.setdefault("tracing_disabled", True)
        return RunConfig(**options)
    return run_config


def is_available() -> bool:
    """Return True if the openai-agents SDK is importable."""
    return _AGENTS_AVAILABLE


def openai_agents_get_info() -> dict:
    """Return OpenAI Agents SDK integration info for discovery/registry."""
    version = None
    if _AGENTS_AVAILABLE:
        from importlib.metadata import PackageNotFoundError, version as package_version

        try:
            version = package_version("openai-agents")
        except PackageNotFoundError:
            version = None
    return {
        "name": "OpenAI Agents SDK",
        "repo": "https://github.com/openai/openai-agents-python",
        "license": "MIT",
        "available": _AGENTS_AVAILABLE,
        "version": version,
        "load_error": _AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_available",
            "make_agent",
            "tool",
            "run_sync",
            "run_async",
            "openai_agents_memory_add",
            "openai_agents_memory_search",
        ],
        "registry_operations": ["info", "add_memory", "search_memory"],
    }


def make_agent(
    name: str,
    instructions: str,
    tools: list[Any] | None = None,
    **options: Any,
):
    """Create an SDK Agent; accepts native Agent options such as model and guardrails."""
    sdk = _require_agents()
    return sdk.Agent(
        name=name,
        instructions=instructions,
        tools=list(tools or []),
        **options,
    )


def tool(fn=None, **options: Any):
    """Wrap an OKTIMAS callable as a native SDK function tool."""
    sdk = _require_agents()
    decorator = sdk.function_tool(**options)
    return decorator(fn) if fn is not None else decorator


def run_sync(
    agent: Any,
    prompt: str,
    *,
    approved: bool = False,
    run_config: Any = None,
    **options: Any,
):
    """Run an agent after explicit approval for its external model-provider call."""
    _require_approval(approved)
    sdk = _require_agents()
    if agent is None:
        raise ValueError("agent must be created before running")
    return sdk.Runner.run_sync(
        agent,
        prompt,
        run_config=_build_run_config(run_config),
        **options,
    )


async def run_async(
    agent: Any,
    prompt: str,
    *,
    approved: bool = False,
    run_config: Any = None,
    **options: Any,
):
    """Run an agent asynchronously after explicit approval for the external call."""
    _require_approval(approved)
    sdk = _require_agents()
    if agent is None:
        raise ValueError("agent must be created before running")
    return await sdk.Runner.run(
        agent,
        prompt,
        run_config=_build_run_config(run_config),
        **options,
    )


def openai_agents_memory_add(text: str, namespace: str = "openai_agents") -> str:
    """Add memory using OpenAI Agents SDK format, stored in OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_agents_memory_search(query: str, namespace: str = "openai_agents",
                                k: int = 3) -> list:
    """Search memory using OpenAI Agents SDK query format, using OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_available",
    "openai_agents_get_info",
    "make_agent",
    "tool",
    "run_sync",
    "run_async",
    "openai_agents_memory_add",
    "openai_agents_memory_search",
]

# Log integration status
if _AGENTS_AVAILABLE:
    _logger.info("OpenAI Agents SDK integration loaded successfully")
else:
    _logger.debug("OpenAI Agents SDK not available - integration will be no-op")


def is_openai_agents_available() -> bool:
    """Return True when the underlying package is importable."""
    return bool(globals().get("_AGENTS_AVAILABLE", False))
