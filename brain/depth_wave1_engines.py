# -*- coding: utf-8 -*-
"""DEPTH WAVE 1 — real engine tier for the 10 agent-framework rows.

Mission 2027 / P1: rows ko shared planning engines se nikaal kar asli engines
par lana. Ye module 10 frameworks ke liye **offline, deterministic** real
operations deta hai:

    7 installed libraries (asli framework code chalta hai):
        langchain (langchain-core 1.4.x), langgraph (1.2.x),
        autogen (autogen-agentchat 0.7.x), openai-agents (0.24.x),
        smolagents (1.26.x), pydantic-ai (2.77.x), haystack (3.4.x)

    3 not installed — native deterministic engines (framework ka public
    contract, pure Python, no install):
        crewai (task graph / context order / deliverable check),
        google adk (Sequential / Parallel / Loop workflow agents + state),
        dspy (signature parser, metrics, demo selection)

Har function `{"ok": True/False, ...}` deta hai; kabhi raise nahi karta.
Third-party imports function ke andar hain -> module import fast + safe.

Provenance: no upstream source copied; public API contract + docs. Licences:
langchain MIT, langgraph MIT, autogen MIT, openai-agents MIT, smolagents
Apache-2.0, pydantic-ai MIT, haystack Apache-2.0, crewai MIT, google-adk
Apache-2.0, dspy MIT.
"""
from __future__ import annotations

import asyncio
import json
import operator
from typing import Any, Dict, List, Optional, TypedDict


# --------------------------------------------------------------------------- #
# shared helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    """JSON string / list / tuple -> list; anything else -> single-item list."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return []
        if text[0] in "[{":
            try:
                parsed = json.loads(text)
                return parsed if isinstance(parsed, list) else [parsed]
            except Exception:  # noqa: BLE001 - fall through to newline split
                pass
        return [ln.strip() for ln in text.splitlines() if ln.strip()]
    return [value]


def _as_dict(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, dict) else {}
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _error(exc: BaseException) -> Dict[str, Any]:
    return {"ok": False, "error": "%s: %s" % (type(exc).__name__, str(exc)[:220])}


# --------------------------------------------------------------------------- #
# 1) LangChain — PromptTemplate + RunnableLambda chains (real langchain-core)
# --------------------------------------------------------------------------- #
def _lc_ops() -> Dict[str, Any]:
    def _fail(_v):
        raise RuntimeError("planned-failure")

    return {
        "double": lambda v: v * 2,
        "square": lambda v: v * v,
        "inc": lambda v: v + 1,
        "dec": lambda v: v - 1,
        "negate": lambda v: -v,
        "upper": lambda v: str(v).upper(),
        "lower": lambda v: str(v).lower(),
        "strip": lambda v: str(v).strip(),
        "length": lambda v: len(v),
        "fail": _fail,
    }


def _lc_chain(steps: str):
    """'double,inc' -> RunnableLambda chain (raises KeyError on unknown op)."""
    from langchain_core.runnables import RunnableLambda

    ops = _lc_ops()
    names = [s.strip() for s in str(steps or "").replace("|", ",").split(",") if s.strip()]
    if not names:
        raise ValueError("steps required (comma separated, e.g. 'double,inc')")
    unknown = [n for n in names if n not in ops]
    if unknown:
        raise ValueError("unknown step(s): %s" % ", ".join(unknown))
    chain = RunnableLambda(ops[names[0]])
    for name in names[1:]:
        chain = chain | RunnableLambda(ops[name])
    return chain, names


def langchain_format_prompt(template: str, variables: Any = None) -> Dict[str, Any]:
    """Fill a LangChain PromptTemplate; missing variables are reported, not faked."""
    try:
        from langchain_core.prompts import PromptTemplate

        if not str(template or "").strip():
            return {"ok": False, "error": "template is required"}
        prompt = PromptTemplate.from_template(str(template))
        out = prompt.invoke(_as_dict(variables))
        text = out.to_string() if hasattr(out, "to_string") else str(out)
        return {"ok": True, "text": text, "engine": "langchain-core", "variables": sorted(_as_dict(variables))}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def langchain_run_chain(steps: str, value: Any = 2) -> Dict[str, Any]:
    """Run a real RunnableLambda pipeline over `value`."""
    try:
        chain, names = _lc_chain(steps)
        result = chain.invoke(value)
        return {"ok": True, "engine": "langchain-core", "steps": names, "result": result}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def langchain_run_parallel(spec: str, value: Any = 3) -> Dict[str, Any]:
    """RunnableParallel: 'a=double,b=square' -> {'a':6,'b':9} (real langchain-core)."""
    try:
        from langchain_core.runnables import RunnableLambda, RunnableParallel

        ops = _lc_ops()
        pairs = [p.strip() for p in str(spec or "").split(",") if p.strip()]
        branches = {}
        for pair in pairs:
            if "=" not in pair:
                return {"ok": False, "error": "spec must be name=op pairs"}
            name, _, op = pair.partition("=")
            name, op = name.strip(), op.strip()
            if op not in ops:
                return {"ok": False, "error": "unknown op: %s" % op}
            branches[name] = RunnableLambda(ops[op])
        if not branches:
            return {"ok": False, "error": "spec is empty"}
        result = RunnableParallel(**branches).invoke(value)
        return {"ok": True, "engine": "langchain-core", "result": result}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def langchain_run_fallbacks(steps: str, fallback_steps: str, value: Any = 4) -> Dict[str, Any]:
    """`.with_fallbacks(...)` — primary chain fails -> fallback chain serves."""
    try:
        from langchain_core.runnables import RunnableLambda

        primary, primary_names = _lc_chain(steps)
        fallback, fallback_names = _lc_chain(fallback_steps)
        chained = primary.with_fallbacks([fallback])
        result = chained.invoke(value)
        return {"ok": True, "engine": "langchain-core", "result": result,
                "primary": primary_names, "fallback": fallback_names}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 2) LangGraph — StateGraph + conditional edges + checkpointer (real langgraph)
# --------------------------------------------------------------------------- #
class _GraphState(TypedDict, total=False):
    x: Any
    trace: List[str]


def _lg_state_schema():
    from typing import Annotated

    class GraphState(TypedDict, total=False):
        x: Any
        trace: Any  # Annotated below via __annotations__ patch for operator.add

    GraphState.__annotations__["trace"] = Annotated[list, operator.add]
    return GraphState


def _lg_node(ops: Dict[str, Any], op: str, name: str):
    def _run(state):
        return {"x": ops[op](state.get("x")), "trace": [name]}
    return _run


def langgraph_run_graph(steps: str, value: Any = 1) -> Dict[str, Any]:
    """Linear StateGraph: START -> step1 -> ... -> END (real langgraph)."""
    try:
        from langgraph.graph import END, START, StateGraph

        ops = _lc_ops()
        names = [s.strip() for s in str(steps or "").replace("|", ",").split(",") if s.strip()]
        if not names:
            return {"ok": False, "error": "steps required"}
        unknown = [n for n in names if n not in ops]
        if unknown:
            return {"ok": False, "error": "unknown step(s): %s" % ", ".join(unknown)}
        graph = StateGraph(_lg_state_schema())
        for name in names:
            graph.add_node(name, _lg_node(ops, name, name))
        graph.add_edge(START, names[0])
        for a, b in zip(names, names[1:]):
            graph.add_edge(a, b)
        graph.add_edge(names[-1], END)
        result = graph.compile().invoke({"x": value, "trace": []})
        return {"ok": True, "engine": "langgraph", "x": result.get("x"),
                "trace": result.get("trace"), "steps": names}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def langgraph_run_branch(value: Any = 3, threshold: Any = 5) -> Dict[str, Any]:
    """Conditional edge: x >= threshold -> 'big' else 'small' (real langgraph)."""
    try:
        from langgraph.graph import END, START, StateGraph

        threshold = float(threshold)
        graph = StateGraph(_lg_state_schema())
        graph.add_node("check", lambda s: {"trace": ["check"]})
        graph.add_node("big", lambda s: {"x": (s.get("x") or 0) + 100, "trace": ["big"]})
        graph.add_node("small", lambda s: {"x": s.get("x"), "trace": ["small"]})
        graph.add_edge(START, "check")
        graph.add_conditional_edges(
            "check", lambda s: "big" if float(s.get("x") or 0) >= threshold else "small",
            {"big": "big", "small": "small"})
        graph.add_edge("big", END)
        graph.add_edge("small", END)
        result = graph.compile().invoke({"x": value, "trace": []})
        trace = result.get("trace") or []
        branch = "big" if "big" in trace else "small"
        return {"ok": True, "engine": "langgraph", "x": result.get("x"),
                "branch": branch, "trace": trace}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def langgraph_run_checkpoint(steps: str, value: Any = 1, thread_id: str = "oktimas") -> Dict[str, Any]:
    """Two invoke() calls on one InMemorySaver thread (real langgraph checkpoint)."""
    try:
        from langgraph.checkpoint.memory import InMemorySaver
        from langgraph.graph import END, START, StateGraph

        ops = _lc_ops()
        names = [s.strip() for s in str(steps or "").replace("|", ",").split(",") if s.strip()]
        if not names:
            return {"ok": False, "error": "steps required"}
        graph = StateGraph(_lg_state_schema())
        for name in names:
            graph.add_node(name, _lg_node(ops, name, name))
        graph.add_edge(START, names[0])
        for a, b in zip(names, names[1:]):
            graph.add_edge(a, b)
        graph.add_edge(names[-1], END)
        app = graph.compile(checkpointer=InMemorySaver())
        config = {"configurable": {"thread_id": str(thread_id or "oktimas")}}
        r1 = app.invoke({"x": value, "trace": []}, config)
        r2 = app.invoke({"x": r1.get("x"), "trace": []}, config)
        state = app.get_state(config)
        return {"ok": True, "engine": "langgraph", "runs": [r1.get("x"), r2.get("x")],
                "trace": list((state.values or {}).get("trace") or [])}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 3) AutoGen — termination conditions over chat messages (real autogen-agentchat)
# --------------------------------------------------------------------------- #
def autogen_check_termination(messages: Any, max_messages: Any = 3,
                              stop_text: str = "TERMINATE") -> Dict[str, Any]:
    """Evaluate a composed termination condition (MaxMessages | TextMention)."""
    try:
        from autogen_agentchat.conditions import (MaxMessageTermination,
                                                  TextMentionTermination)
        from autogen_agentchat.messages import TextMessage

        lines = [str(m) for m in _as_list(messages)]
        if not lines:
            return {"ok": False, "error": "messages required (list or newline text)"}
        msgs = [TextMessage(content=line, source=("user" if i % 2 == 0 else "assistant"))
                for i, line in enumerate(lines)]
        condition = MaxMessageTermination(int(max_messages)) | TextMentionTermination(str(stop_text))
        result = asyncio.run(condition(msgs))
        return {"ok": True, "engine": "autogen-agentchat",
                "terminated": result is not None,
                "reason": str(getattr(result, "content", "") or "")[:200],
                "message_count": len(msgs)}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 4) OpenAI Agents SDK — function_tool schema + Agent construction (real lib)
# --------------------------------------------------------------------------- #
def openai_agents_tool_schema() -> Dict[str, Any]:
    """Build a real `function_tool` and report its generated JSON schema."""
    try:
        from agents import function_tool

        @function_tool
        def add(a: int, b: int) -> int:
            """Add two integers."""
            return a + b

        schema = getattr(add, "params_json_schema", {}) or {}
        return {"ok": True, "engine": "openai-agents", "name": add.name,
                "description": getattr(add, "description", "")[:120],
                "params": sorted((schema.get("properties") or {}).keys()),
                "required": list(schema.get("required") or [])}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def openai_agents_build_agent(name: str = "oktimas", instructions: str = "Be concise and honest.",
                              with_tool: Any = True) -> Dict[str, Any]:
    """Construct a real `Agent` (no model calls — structure validation only)."""
    try:
        from agents import Agent, function_tool

        @function_tool
        def add(a: int, b: int) -> int:
            """Add two integers."""
            return a + b

        tools = [add] if str(with_tool).lower() not in ("false", "0", "no") else []
        agent = Agent(name=str(name or "oktimas"), instructions=str(instructions or ""), tools=tools)
        names = [getattr(t, "name", "?") for t in (agent.tools or [])]
        return {"ok": True, "engine": "openai-agents", "name": agent.name,
                "instructions": agent.instructions, "tools": names}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 5) Smolagents — sandboxed python executor + Tool contract (real smolagents)
# --------------------------------------------------------------------------- #
def smolagents_run_python(code: str, allowed: str = "math,statistics,json,datetime,itertools,collections") -> Dict[str, Any]:
    """Execute python in smolagents' LocalPythonExecutor (restricted imports)."""
    try:
        from smolagents.local_python_executor import LocalPythonExecutor

        if not str(code or "").strip():
            return {"ok": False, "error": "code is required"}
        imports = [x.strip() for x in str(allowed or "").split(",") if x.strip()]
        executor = LocalPythonExecutor(additional_authorized_imports=imports)
        executor.send_tools({})
        res = executor(str(code))
        return {"ok": True, "engine": "smolagents", "output": res.output,
                "stdout": str(getattr(res, "stdout", "") or ""), "allowed": imports}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def smolagents_tool_call(a: Any = 2, b: Any = 3) -> Dict[str, Any]:
    """Define a real smolagents Tool subclass and call it (schema-validated)."""
    try:
        from smolagents import Tool

        class AddTool(Tool):
            name = "add"
            description = "Add two integers."
            inputs = {"a": {"type": "integer", "description": "first addend"},
                      "b": {"type": "integer", "description": "second addend"}}
            output_type = "integer"

            def forward(self, a, b):
                return int(a) + int(b)

        tool = AddTool()
        result = tool(int(a), int(b))
        return {"ok": True, "engine": "smolagents", "tool": tool.name,
                "inputs": sorted(tool.inputs), "result": result}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 6) Pydantic-AI — Agent + TestModel offline run (real pydantic_ai)
# --------------------------------------------------------------------------- #
def pydantic_ai_run(prompt: str = "Say hello", instructions: str = "Be brief.") -> Dict[str, Any]:
    """Run a real pydantic-ai Agent with the offline TestModel (no network)."""
    try:
        from pydantic_ai import Agent
        from pydantic_ai.models.test import TestModel

        if not str(prompt or "").strip():
            return {"ok": False, "error": "prompt is required"}
        agent = Agent(TestModel(), instructions=str(instructions or ""))
        result = agent.run_sync(str(prompt))
        usage = getattr(result, "usage", None)
        return {"ok": True, "engine": "pydantic-ai", "output": str(getattr(result, "output", result))[:300],
                "requests": getattr(usage, "requests", 0) if usage is not None else 0,
                "model": "test"}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 7) Haystack — real Pipeline + DocumentSplitter (real haystack-ai)
# --------------------------------------------------------------------------- #
def haystack_split_text(text: str, split_length: Any = 2, split_by: str = "word") -> Dict[str, Any]:
    """Split a document with haystack DocumentSplitter inside a real Pipeline."""
    try:
        from haystack import Document, Pipeline
        from haystack.components.preprocessors import DocumentSplitter

        if not str(text or "").strip():
            return {"ok": False, "error": "text is required"}
        n = int(split_length)
        if n < 1:
            return {"ok": False, "error": "split_length must be >= 1"}
        splitter = DocumentSplitter(split_by=str(split_by or "word"), split_length=n)
        pipe = Pipeline()
        pipe.add_component("splitter", splitter)
        out = pipe.run({"splitter": {"documents": [Document(content=str(text))]}})
        docs = out["splitter"]["documents"]
        chunks = [d.content for d in docs]
        return {"ok": True, "engine": "haystack-ai", "count": len(chunks), "chunks": chunks}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 8) CrewAI (not installed) — native task-graph engine
# --------------------------------------------------------------------------- #
def crewai_plan_crew(agents: Any, tasks: Any, process: str = "sequential") -> Dict[str, Any]:
    """Validate a crew and resolve task execution order from context edges.

    Contract (public CrewAI shape): agents[role/goal], tasks[description,
    expected_output, agent?, context?]. Context is a list of task indices the
    task depends on. Unknown agents and cycles are reported, never hidden.
    """
    try:
        agent_list = _as_list(agents)
        task_list = _as_list(tasks)
        if not agent_list:
            return {"ok": False, "error": "agents required (list of {role, goal})"}
        if not task_list:
            return {"ok": False, "error": "tasks required (list of {description})"}
        proc = str(process or "sequential").strip().lower()
        if proc not in ("sequential", "hierarchical"):
            return {"ok": False, "error": "process must be sequential or hierarchical"}
        roles = []
        for a in agent_list:
            if not isinstance(a, dict) or not str(a.get("role") or "").strip():
                return {"ok": False, "error": "every agent needs a role"}
            roles.append(str(a["role"]).strip())
        n = len(task_list)
        deps: List[List[int]] = []
        for i, t in enumerate(task_list):
            if not isinstance(t, dict) or not str(t.get("description") or "").strip():
                return {"ok": False, "error": "task %d needs a description" % i}
            ctx = t.get("context") or []
            ctx = [int(c) for c in (ctx if isinstance(ctx, (list, tuple)) else [ctx])]
            for c in ctx:
                if c < 0 or c >= n or c == i:
                    return {"ok": False, "error": "task %d has invalid context %s" % (i, c)}
            deps.append(ctx)
        # topological order (stable: lowest index first on ties)
        done: List[int] = []
        remaining = set(range(n))
        while remaining:
            ready = sorted(i for i in remaining if all(d in done for d in deps[i]))
            if not ready:
                return {"ok": False, "error": "context cycle among tasks: %s" % sorted(remaining)}
            done.extend(ready)
            remaining -= set(ready)
            done = done[: len(done)]  # deterministic order
            if len(done) > n:
                break
        order = []
        seen: set = set()
        for i in done:
            if i not in seen:
                order.append(i)
                seen.add(i)
        steps = []
        for i in order:
            t = task_list[i]
            who = str(t.get("agent") or "").strip()
            if who and who not in roles:
                return {"ok": False, "error": "task %d assigned to unknown agent %r" % (i, who)}
            if not who:
                who = roles[0] if proc == "hierarchical" else roles[i % len(roles)]
            steps.append({"task": i, "agent": who, "after": deps[i],
                          "description": str(t.get("description"))[:160],
                          "expected_output": str(t.get("expected_output") or "")[:120]})
        return {"ok": True, "engine": "crewai-native", "process": proc,
                "agents": roles, "order": order, "steps": steps}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def crewai_check_deliverable(output: str, expected_output: str, threshold: Any = 0.5) -> Dict[str, Any]:
    """Deterministic coverage check: output vs expected_output keywords."""
    try:
        out = str(output or "").lower()
        exp = str(expected_output or "").lower()
        if not out.strip():
            return {"ok": False, "error": "output is required"}
        if not exp.strip():
            return {"ok": False, "error": "expected_output is required"}
        words = [w for w in __import__("re").findall(r"[a-z0-9]+", exp) if len(w) > 2]
        if not words:
            words = exp.split()
        hit = [w for w in words if w in out]
        score = len(hit) / len(words) if words else 0.0
        missing = sorted({w for w in words if w not in out})
        return {"ok": True, "engine": "crewai-native", "score": round(score, 3),
                "passed": score >= float(threshold), "matched": len(hit),
                "total": len(words), "missing": missing[:20]}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 9) Google ADK (not installed) — native workflow-agent engine
# --------------------------------------------------------------------------- #
def adk_run_workflow(kind: str = "sequential", steps: Any = None, state: Any = None,
                     max_iterations: Any = 1) -> Dict[str, Any]:
    """Run a workflow-agent graph over a state dict (Sequential/Parallel/Loop).

    Step spec: "name:action:arg" where action is:
      inc:<key> | dec:<key> | set:<key>=<value> | append:<key> | noop
    Sequential runs in order; Parallel runs all on the initial state and merges
    (append keys concatenate in step order, set keys: last writer wins);
    Loop repeats the sequence max_iterations times.
    """
    try:
        k = str(kind or "sequential").strip().lower()
        if k not in ("sequential", "parallel", "loop"):
            return {"ok": False, "error": "kind must be sequential, parallel or loop"}
        raw = _as_list(steps)
        if not raw:
            return {"ok": False, "error": "steps required"}
        parsed = []
        for spec in raw:
            parts = str(spec).split(":", 2)
            if len(parts) < 2:
                return {"ok": False, "error": "bad step spec: %r" % spec}
            name, action = parts[0].strip(), parts[1].strip()
            arg = parts[2].strip() if len(parts) > 2 else ""
            if action not in ("inc", "dec", "set", "append", "noop"):
                return {"ok": False, "error": "unknown action: %s" % action}
            if action in ("inc", "dec", "append") and not arg:
                return {"ok": False, "error": "action %s needs a key: %r" % (action, spec)}
            parsed.append((name, action, arg))

        def apply(st: Dict[str, Any], step) -> None:
            _name, action, arg = step
            if action == "inc":
                st[arg] = (st.get(arg) or 0) + 1
            elif action == "dec":
                st[arg] = (st.get(arg) or 0) - 1
            elif action == "append":
                st.setdefault(arg, [])
                st[arg] = list(st.get(arg) or []) + [_name]
            elif action == "set":
                key, _, val = arg.partition("=")
                if key:
                    st[key] = val
            # noop: nothing

        base = _as_dict(state)
        trace: List[str] = []
        if k == "parallel":
            final: Dict[str, Any] = dict(base)
            for step in parsed:
                branch = dict(base)
                apply(branch, step)
                trace.append(step[0])
                for key, val in branch.items():
                    if key in base and val == base.get(key):
                        continue                      # branch ne is key ko chhua nahi
                    if isinstance(val, list) and isinstance(base.get(key), list):
                        extra = val[len(base[key]):] if len(val) > len(base[key]) else []
                        final[key] = list(final.get(key) or []) + [
                            v for v in extra if v not in (final.get(key) or [])]
                    else:
                        final[key] = val
            return {"ok": True, "engine": "google-adk-native", "kind": k,
                    "state": final, "trace": trace}
        final = dict(base)
        iterations = int(max_iterations) if k == "loop" else 1
        if iterations < 1:
            return {"ok": False, "error": "max_iterations must be >= 1"}
        for _ in range(iterations):
            for step in parsed:
                apply(final, step)
                trace.append(step[0])
        return {"ok": True, "engine": "google-adk-native", "kind": k,
                "state": final, "trace": trace, "iterations": iterations}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# 10) DSPy (not installed) — native signature / metric / demo selection
# --------------------------------------------------------------------------- #
def dspy_parse_signature(signature: str) -> Dict[str, Any]:
    """'context, question -> answer' -> {'inputs': [...], 'outputs': [...]}."""
    try:
        text = str(signature or "").strip()
        if "->" not in text:
            return {"ok": False, "error": "signature must contain '->'"}
        left, _, right = text.partition("->")
        inputs = [x.strip() for x in left.split(",") if x.strip()]
        outputs = [x.strip() for x in right.split(",") if x.strip()]
        if not inputs or not outputs:
            return {"ok": False, "error": "signature needs at least one input and one output"}
        return {"ok": True, "engine": "dspy-native", "inputs": inputs,
                "outputs": outputs, "field_count": len(inputs) + len(outputs)}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def _tokens(text: str) -> List[str]:
    import re
    return re.findall(r"[a-z0-9]+", str(text).lower())


def dspy_metric_score(prediction: str, gold: str, metric: str = "token_f1") -> Dict[str, Any]:
    """Deterministic DSPy-style metric: exact | contains | token_f1."""
    try:
        p = str(prediction or "").strip().lower()
        g = str(gold or "").strip().lower()
        m = str(metric or "token_f1").strip().lower()
        if m == "exact":
            score = 1.0 if p == g else 0.0
        elif m == "contains":
            score = 1.0 if g and g in p else 0.0
        elif m == "token_f1":
            from collections import Counter
            pt, gt = Counter(_tokens(p)), Counter(_tokens(g))
            common = sum((pt & gt).values())
            if common == 0:
                score = 0.0
            else:
                prec = common / max(1, sum(pt.values()))
                rec = common / max(1, sum(gt.values()))
                score = round(2 * prec * rec / (prec + rec), 4)
        else:
            return {"ok": False, "error": "metric must be exact, contains or token_f1"}
        return {"ok": True, "engine": "dspy-native", "metric": m, "score": score}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


def dspy_select_demos(examples: Any, k: Any = 2) -> Dict[str, Any]:
    """Deterministic bootstrap-style demo selection: top-k by score (stable)."""
    try:
        items = _as_list(examples)
        if not items:
            return {"ok": False, "error": "examples required (list of {input, output, score?})"}
        kk = max(1, int(k))
        scored = []
        for idx, item in enumerate(items):
            if not isinstance(item, dict):
                item = {"input": str(item)}
            score = item.get("score")
            if score is None:
                inner = item.get("output") or item.get("answer") or ""
                score = dspy_metric_score(str(inner), str(item.get("gold") or inner)).get("score", 0.0)
            scored.append((-float(score), idx, item, float(score)))
        scored.sort(key=lambda t: (t[0], t[1]))
        chosen = [{"index": idx, "score": score, **{k2: v for k2, v in item.items() if k2 != "score"}}
                  for _, idx, item, score in scored[:kk]]
        return {"ok": True, "engine": "dspy-native", "count": len(chosen),
                "total": len(items), "demos": chosen}
    except Exception as exc:  # noqa: BLE001
        return _error(exc)


# --------------------------------------------------------------------------- #
# info for the registry / agent discovery
# --------------------------------------------------------------------------- #
ENGINES = {
    "langchain": ("langchain-core", "langchain"),
    "langgraph": ("langgraph", "langgraph"),
    "autogen": ("autogen-agentchat", "autogen_agentchat"),
    "openai-agents": ("openai-agents", "agents"),
    "smolagents": ("smolagents", "smolagents"),
    "pydantic-ai": ("pydantic-ai", "pydantic_ai"),
    "haystack": ("haystack-ai", "haystack"),
    "crewai": (None, "crewai"),
    "google-adk": (None, "google.adk"),
    "dspy": (None, "dspy"),
}


def depth_wave1_get_info() -> Dict[str, Any]:
    """Discovery payload: which of the 10 engines are real-library vs native."""
    import importlib.util as _u

    engines = {}
    for name, (pkg, mod) in ENGINES.items():
        try:
            installed = _u.find_spec(mod) is not None
        except Exception:  # noqa: BLE001
            installed = False
        engines[name] = {"package": pkg, "module": mod, "installed": installed,
                         "tier": "real-library" if installed else "native"}
    return {"ok": True, "wave": 1, "engines": engines,
            "real_count": sum(1 for v in engines.values() if v["installed"]),
            "native_count": sum(1 for v in engines.values() if not v["installed"])}

# Registry tool names this wave registers (must match brain.depth_wave1_tools)
NATIVE_TOOLS = [
    "depth_wave1_info", "langchain_format_prompt", "langchain_run_chain",
    "langchain_run_parallel", "langchain_run_fallbacks", "langgraph_run_graph",
    "langgraph_run_branch", "langgraph_run_checkpoint",
    "autogen_check_termination", "openai_agents_tool_schema",
    "openai_agents_build_agent", "smolagents_run_python",
    "smolagents_tool_call", "pydantic_ai_run", "haystack_split_text",
    "crewai_plan_crew", "crewai_check_deliverable", "adk_run_workflow",
    "dspy_parse_signature", "dspy_metric_score", "dspy_select_demos",
]


def info() -> Dict[str, Any]:
    """Deep-census info(): available + native_tools + engine split."""
    data = depth_wave1_get_info()
    data.update({
        "available": True,
        "native_tools": list(NATIVE_TOOLS),
        "numbers": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "license": "mixed (see module docstring)",
    })
    return data


__all__ = [
    "NATIVE_TOOLS", "info", "ENGINES",
    "langchain_format_prompt", "langchain_run_chain", "langchain_run_parallel",
    "langchain_run_fallbacks", "langgraph_run_graph", "langgraph_run_branch",
    "langgraph_run_checkpoint", "autogen_check_termination",
    "openai_agents_tool_schema", "openai_agents_build_agent",
    "smolagents_run_python", "smolagents_tool_call", "pydantic_ai_run",
    "haystack_split_text", "crewai_plan_crew", "crewai_check_deliverable",
    "adk_run_workflow", "dspy_parse_signature", "dspy_metric_score",
    "dspy_select_demos", "depth_wave1_get_info",
]
