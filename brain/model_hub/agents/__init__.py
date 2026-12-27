"""Registry-ready dispatchers for the four agent-framework integrations."""
from __future__ import annotations

import json
from typing import Any

from ..families._common import as_json, fail, ok
from . import agentlite as al
from . import aios_kernel as aios
from . import deepagents_native as da
from . import roma as roma_mod
from .agentlite import AgentLite, Executor, Planner, TaskGraph
from .aios_kernel import AgentOS, ContextManager, KernelTask, MemoryManager, Scheduler, ToolManager
from .deepagents_native import PlanDelegateAgent, VirtualFS
from .roma import TaskNode

_KERNEL = aios.AgentOS()
_KERNEL.tools.register("echo", lambda text="", **_: {"ok": True, "text": text},
                       description="Echo text back")
_KERNEL.tools.register("now", lambda **_: {"ok": True, "epoch": __import__("time").time()},
                       description="Current epoch time")
_KERNEL.tools.register("sum", lambda a=0, b=0, **_: {"ok": True, "sum": float(a) + float(b)},
                       description="Add two numbers")


def _json(value: Any, default: Any = None) -> Any:
    try:
        return as_json(value, default)
    except ValueError:
        return default


def tool_aios(op: str = "status", name: str = "", action: str = "", payload: Any = None,
              priority: int = 5, depends_on: Any = None, max_tasks: int = 100,
              key: str = "", value: Any = None, query: str = "", k: int = 5,
              agent_id: str = "oktimas", messages: Any = None, max_chars: int = 16000,
              operation: str = "", kwargs: Any = None, tool: str = "",
              args: Any = None, limit: int = 20) -> dict[str, Any]:
    operation_name = (op or "status").strip().lower()
    try:
        if operation_name in ("status", "info", "check"):
            return ok(kernel="aios", **{k: v for k, v in
                                        _KERNEL.syscall(agent_id, "kernel.status").items()
                                        if k != "ok"})
        if operation_name in ("submit", "task"):
            return _KERNEL.syscall(
                agent_id, "scheduler.submit", name=name or "task", action=action or "noop",
                payload=_json(payload, {}) or {}, priority=int(priority),
                depends_on=_json(depends_on, []) or [])
        if operation_name in ("run", "execute"):
            return _KERNEL.syscall(agent_id, "scheduler.run",
                                   max_tasks=int(max_tasks))
        if operation_name in ("memory_add", "remember"):
            return _KERNEL.syscall(agent_id, "memory.add", key=key or name,
                                   value=value if value is not None else query,
                                   metadata=_json(payload, {}) or {})
        if operation_name in ("memory_search", "recall"):
            return _KERNEL.syscall(agent_id, "memory.search", query=query or key, k=int(k))
        if operation_name in ("tool_call", "call"):
            return _KERNEL.syscall(agent_id, "tool.call", tool=tool,
                                   args=_json(args, {}) or {})
        if operation_name in ("tool_list", "tools"):
            return _KERNEL.syscall(agent_id, "tool.list")
        if operation_name in ("context_set",):
            return _KERNEL.syscall(agent_id, "context.set",
                                   messages=_json(messages, []) or [],
                                   max_chars=int(max_chars))
        if operation_name in ("context_get",):
            return _KERNEL.syscall(agent_id, "context.get")
        if operation_name in ("syscall", "call_kernel"):
            return _KERNEL.syscall(agent_id, operation or "kernel.status",
                                   **(_json(kwargs, {}) or {}))
        if operation_name in ("audit", "log"):
            return ok(kernel="aios", audit=_KERNEL.audit[-max(1, int(limit)):],
                      count=len(_KERNEL.audit))
        if operation_name in ("reset", "clear"):
            _KERNEL.reset()
            _KERNEL.tools.register("echo", lambda text="", **_: {"ok": True, "text": text})
            _KERNEL.tools.register("now", lambda **_: {"ok": True,
                                                       "epoch": __import__("time").time()})
            _KERNEL.tools.register("sum", lambda a=0, b=0, **_: {
                "ok": True, "sum": float(a) + float(b)})
            return ok(reset=True)
        return fail("unknown op: %s" % op,
                    ops=["status", "submit", "run", "memory_add", "memory_search",
                         "tool_call", "tool_list", "context_set", "context_get",
                         "syscall", "audit", "reset"])
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), kernel="aios", op=operation_name)


def tool_roma(op: str = "info", goal: str = "", tool: str = "", args: Any = None,
              max_depth: int = 2, breadth: int = 3) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    try:
        if operation in ("info", "status", "check"):
            return ok(framework="roma", style="recursive plan-execute-verify",
                      ops=["plan", "run", "demo", "info"])
        if operation in ("plan", "decompose"):
            return ok(framework="roma", tree=roma_mod.plan(
                goal, max_depth=max_depth, breadth=breadth).to_dict())
        if operation in ("run", "execute"):
            executor = roma_mod.tool_executor(tool, _json(args, {}) or {}) if tool else None
            return roma_mod.run(goal, executor=executor, max_depth=max_depth,
                                breadth=breadth)
        if operation in ("demo", "selftest"):
            result = roma_mod.run(
                goal or "Inspect the request; execute the fix; verify the result",
                executor=lambda node: {"ok": True, "step": node.goal},
                max_depth=1, breadth=3)
            return ok(framework="roma", demo=result)
        return fail("unknown op: %s" % op, ops=["info", "plan", "run", "demo"])
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), framework="roma", op=operation)


def tool_agentlite(op: str = "info", goal: str = "", tool: str = "",
                   args: Any = None, max_tasks: int = 20) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    agent = _AGENTLITE
    try:
        if operation in ("info", "status", "check"):
            return ok(framework="agentlite", style="planner + task graph + executor",
                      ops=["plan", "graph", "run", "trace", "demo"])
        if operation in ("plan", "graph"):
            graph = agent.planner.plan(goal)
            return ok(framework="agentlite", graph=graph.to_dict())
        if operation in ("run", "execute"):
            if tool:
                base = _json(args, {}) or {}

                def _exec(task):
                    from brain.tool_registry import run_tool
                    call_args = dict(base)
                    call_args.setdefault("query", task.params.get("goal", task.name))
                    call_args.setdefault("text", task.params.get("goal", task.name))
                    return run_tool(tool, **call_args)
                agent.executor.register("tool", _exec)
            return agent.run(goal, max_tasks=max_tasks)
        if operation in ("trace", "log"):
            return ok(framework="agentlite", trace=agent.trace[-50:],
                      count=len(agent.trace))
        if operation in ("demo", "selftest"):
            return ok(framework="agentlite", demo=agent.run(
                "Inspect the request\nExecute the fix\nVerify the result",
                max_tasks=10))
        return fail("unknown op: %s" % op,
                    ops=["info", "plan", "graph", "run", "trace", "demo"])
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), framework="agentlite",
                    op=operation)


def tool_deepagents(op: str = "status", goal: str = "", text: str = "", path: str = "",
                    content: str = "", prefix: str = "", tool: str = "",
                    args: Any = None) -> dict[str, Any]:
    return da.tool_deepagents(op=op, goal=goal, text=text, path=path, content=content,
                              prefix=prefix, tool=tool, args=args)


_AGENTLITE = al.AgentLite()
