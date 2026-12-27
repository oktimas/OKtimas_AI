"""AutoGen AgentChat integration for OKTIMAS."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

_AUTOGEN_AVAILABLE = False
_AUTOGEN_IMPORT_ERROR: str | None = None
try:
    from autogen_agentchat.agents import AssistantAgent
    _AUTOGEN_AVAILABLE = True
except Exception as exc:
    AssistantAgent = None
    _AUTOGEN_IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

from brain import memory_layer as ml


def is_autogen_available() -> bool:
    """Check whether the official AutoGen AgentChat API is importable."""
    return _AUTOGEN_AVAILABLE


def get_autogen_status() -> str:
    """Describe availability and upstream maintenance status."""
    if _AUTOGEN_AVAILABLE:
        return "AutoGen AgentChat available; upstream archived"
    if _AUTOGEN_IMPORT_ERROR:
        return f"AutoGen AgentChat unavailable ({_AUTOGEN_IMPORT_ERROR})"
    return "AutoGen AgentChat unavailable"


def autogen_memory_add(text: str, namespace: str = "autogen") -> str:
    """Add memory using AutoGen format, but stored in OKTIMAS memory layer."""
    full_text = f"[autogen] {text}"
    return ml.mem_add(full_text, ns=namespace)


def autogen_memory_search(query: str, namespace: str = "autogen", k: int = 3) -> list:
    """Search memory using AutoGen query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def autogen_get_info() -> dict:
    """Discovery metadata for the AutoGen integration (registry contract)."""
    return {
        "name": "AutoGen",
        "available": _AUTOGEN_AVAILABLE,
        "status": get_autogen_status(),
        "load_error": _AUTOGEN_IMPORT_ERROR,
        "namespace": "autogen",
        "source": "microsoft/autogen",
        "repo": "https://github.com/microsoft/autogen",
        "package": "autogen-agentchat",
        "license": "MIT (AgentChat package code)",
        "license_note": (
            "The repository's non-code content is CC BY 4.0; no upstream "
            "repository files are vendored by this integration."
        ),
        "maintenance_status": "archived",
        "production_note": (
            "Upstream is archived and recommends its successor for new "
            "production systems; evaluate this dependency before deployment."
        ),
        "capabilities": ["is_autogen_available", "get_autogen_status",
                         "create_agent_conversation", "autogen_memory_add",
                         "autogen_memory_search", "autogen_record_output"],
    }


def create_agent_conversation(
    config: Mapping[str, Any] | str | None = None,
    system_message: str | None = None,
    **kwargs: Any,
):
    """Create an AgentChat assistant using a model client or OpenAI model name.

    Returns ``None`` when the optional AgentChat package is unavailable.
    """
    if not _AUTOGEN_AVAILABLE:
        return None

    if isinstance(config, str):
        model = config
        options = dict(kwargs)
    else:
        options = dict(config) if isinstance(config, Mapping) else {}
        options.update(kwargs)
        model = options.pop("model", None)

    if "llm_config" in options:
        raise ValueError(
            "llm_config belongs to the legacy AutoGen API; pass a "
            "model_client or an OpenAI model name instead."
        )
    if model and "model_client" in options:
        raise ValueError("Pass either model or model_client, not both.")

    model_client = options.pop("model_client", None)
    if model_client is None:
        if not model:
            raise ValueError(
                "AutoGen AgentChat requires a model_client or an OpenAI "
                "model name."
            )
        try:
            from autogen_ext.models.openai import OpenAIChatCompletionClient
        except ImportError as exc:
            raise RuntimeError(
                "OpenAI model-name support requires autogen-ext[openai]."
            ) from exc
        model_client = OpenAIChatCompletionClient(model=model)

    options.setdefault("name", "oktimas_agent")
    if system_message is not None:
        options.setdefault("system_message", system_message)
    return AssistantAgent(model_client=model_client, **options)


def autogen_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[autogen] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


__all__ = [
    "is_autogen_available",
    "get_autogen_status",
    "create_agent_conversation",
    "autogen_memory_add",
    "autogen_memory_search",
    "autogen_get_info",
    "autogen_record_output",
]