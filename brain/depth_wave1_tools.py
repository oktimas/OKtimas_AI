# -*- coding: utf-8 -*-
"""Registry tool specs for DEPTH WAVE 1 (real engine tier).

`tool_registry.py` ke ek block me ye import hota hai:
    from brain.depth_wave1_tools import tool_specs as _dw1_specs
    TOOLS.update(_dw1_specs())
"""
from __future__ import annotations

from typing import Any, Dict

# (tool name, engine function, params, description)
_SPECS = [
    ("depth_wave1_info", "depth_wave1_get_info", [],
     "Depth wave 1 real engines: 10 agent frameworks — which real library vs native."),
    ("langchain_format_prompt", "langchain_format_prompt", ["template", "variables"],
     "LangChain PromptTemplate: fill {variables} into a template (real langchain-core)."),
    ("langchain_run_chain", "langchain_run_chain", ["steps", "value"],
     "LangChain RunnableLambda chain (comma-separated ops: double,inc,square,negate,upper...)."),
    ("langchain_run_parallel", "langchain_run_parallel", ["spec", "value"],
     "LangChain RunnableParallel: 'a=double,b=square' over a value."),
    ("langchain_run_fallbacks", "langchain_run_fallbacks", ["steps", "fallback_steps", "value"],
     "LangChain with_fallbacks: primary chain fails -> fallback chain runs."),
    ("langgraph_run_graph", "langgraph_run_graph", ["steps", "value"],
     "LangGraph StateGraph: START -> steps -> END over state {x, trace}."),
    ("langgraph_run_branch", "langgraph_run_branch", ["value", "threshold"],
     "LangGraph conditional edge: value >= threshold -> 'big' else 'small'."),
    ("langgraph_run_checkpoint", "langgraph_run_checkpoint", ["steps", "value", "thread_id"],
     "LangGraph InMemorySaver checkpointer: two invokes on one thread."),
    ("autogen_check_termination", "autogen_check_termination", ["messages", "max_messages", "stop_text"],
     "AutoGen termination condition: MaxMessageTermination | TextMentionTermination."),
    ("openai_agents_tool_schema", "openai_agents_tool_schema", [],
     "OpenAI Agents SDK function_tool: generated JSON schema of a real tool."),
    ("openai_agents_build_agent", "openai_agents_build_agent", ["name", "instructions", "with_tool"],
     "OpenAI Agents SDK: construct a real Agent with tools (no model call)."),
    ("smolagents_run_python", "smolagents_run_python", ["code", "allowed"],
     "Smolagents LocalPythonExecutor: run python with restricted imports (sandbox)."),
    ("smolagents_tool_call", "smolagents_tool_call", ["a", "b"],
     "Smolagents Tool subclass contract: schema + call."),
    ("pydantic_ai_run", "pydantic_ai_run", ["prompt", "instructions"],
     "Pydantic-AI Agent with offline TestModel: run_sync (no network)."),
    ("haystack_split_text", "haystack_split_text", ["text", "split_length", "split_by"],
     "Haystack Pipeline + DocumentSplitter: split a document into chunks."),
    ("crewai_plan_crew", "crewai_plan_crew", ["agents", "tasks", "process"],
     "CrewAI native engine: validate crew, resolve task-context order, cycle detection."),
    ("crewai_check_deliverable", "crewai_check_deliverable", ["output", "expected_output", "threshold"],
     "CrewAI native engine: deterministic deliverable coverage check."),
    ("adk_run_workflow", "adk_run_workflow", ["kind", "steps", "state", "max_iterations"],
     "Google ADK native engine: Sequential/Parallel/Loop workflow agents over a state dict."),
    ("dspy_parse_signature", "dspy_parse_signature", ["signature"],
     "DSPy native engine: parse 'inputs -> outputs' signature."),
    ("dspy_metric_score", "dspy_metric_score", ["prediction", "gold", "metric"],
     "DSPy native engine: exact / contains / token_f1 metric."),
    ("dspy_select_demos", "dspy_select_demos", ["examples", "k"],
     "DSPy native engine: deterministic bootstrap few-shot demo selection."),
]


def _wrap(fn_name: str, desc: str):
    def _fn(**kw):
        import importlib

        mod = importlib.import_module("brain.depth_wave1_engines")
        return getattr(mod, fn_name)(**kw)

    _fn.__name__ = fn_name
    _fn.__doc__ = desc
    return _fn


def tool_specs() -> Dict[str, Dict[str, Any]]:
    """name -> registry spec {func, desc, params}."""
    out: Dict[str, Dict[str, Any]] = {}
    for name, fn_name, params, desc in _SPECS:
        out[name] = {"func": _wrap(fn_name, desc), "desc": desc, "params": list(params)}
    return out


__all__ = ["tool_specs"]
