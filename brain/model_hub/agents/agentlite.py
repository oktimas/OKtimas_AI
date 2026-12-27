"""Native AgentLite-style task-graph agent.

Planner -> task graph -> executor -> trace. Independent implementation of the
lightweight agent architecture; upstream is Apache-2.0 and only the pattern is
reused, not code.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping


def _now() -> float:
    return time.time()


@dataclass
class GraphTask:
    name: str
    action: str = "noop"
    params: dict[str, Any] = field(default_factory=dict)
    depends_on: list[str] = field(default_factory=list)
    task_id: str = ""
    status: str = "pending"      # pending | ready | running | done | failed
    result: Any = None
    error: str = ""
    attempts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id, "name": self.name, "action": self.action,
            "params": self.params, "depends_on": list(self.depends_on),
            "status": self.status, "result": self.result, "error": self.error,
            "attempts": self.attempts,
        }


class TaskGraph:
    def __init__(self) -> None:
        self._tasks: dict[str, GraphTask] = {}
        self._order: list[str] = []

    def add(self, task: GraphTask) -> str:
        if not task.task_id:
            task.task_id = "t%03d" % (len(self._tasks) + 1)
        if task.task_id in self._tasks:
            raise ValueError("duplicate task id: %s" % task.task_id)
        for dep in task.depends_on:
            if dep not in self._tasks:
                raise ValueError("unknown dependency: %s" % dep)
        self._tasks[task.task_id] = task
        self._order.append(task.task_id)
        return task.task_id

    def get(self, task_id: str) -> GraphTask:
        return self._tasks[task_id]

    def topo(self) -> list[GraphTask]:
        indegree = {tid: len(t.depends_on) for tid, t in self._tasks.items()}
        children: dict[str, list[str]] = {tid: [] for tid in self._tasks}
        for tid, task in self._tasks.items():
            for dep in task.depends_on:
                children[dep].append(tid)
        queue = [tid for tid in self._order if indegree[tid] == 0]
        out = []
        while queue:
            tid = queue.pop(0)
            out.append(self._tasks[tid])
            for child in children[tid]:
                indegree[child] -= 1
                if indegree[child] == 0:
                    queue.append(child)
        if len(out) != len(self._tasks):
            raise ValueError("task graph contains a cycle")
        return out

    def ready(self) -> list[GraphTask]:
        done = {tid for tid, t in self._tasks.items() if t.status == "done"}
        return [t for t in self.topo()
                if t.status in ("pending", "ready")
                and all(dep in done for dep in t.depends_on)]

    def run(self, executor: Callable[[GraphTask], Any], max_tasks: int = 100) -> dict:
        runs = []
        for _ in range(max(1, int(max_tasks))):
            ready = self.ready()
            if not ready:
                break
            task = ready[0]
            task.status = "running"
            task.attempts += 1
            started = _now()
            try:
                task.result = executor(task)
                task.status = "done"
            except Exception as exc:  # noqa: BLE001
                task.error = "%s: %s" % (type(exc).__name__, exc)
                task.status = "failed"
            runs.append({"task": task.to_dict(),
                         "ms": round((_now() - started) * 1000, 3)})
        pending = [t.to_dict() for t in self._tasks.values()
                   if t.status in ("pending", "ready", "running")]
        return {"ok": not any(t.status == "failed" for t in self._tasks.values()),
                "runs": runs, "count": len(runs), "pending": pending,
                "graph": self.to_dict()}

    def to_dict(self) -> dict[str, Any]:
        return {"tasks": [t.to_dict() for t in self.topo()],
                "edges": [[dep, tid] for tid, t in self._tasks.items()
                          for dep in t.depends_on]}

    def reset(self) -> None:
        self._tasks.clear()
        self._order.clear()


class Planner:
    """Deterministic rule-based planner; no model call required."""

    def plan(self, goal: str) -> TaskGraph:
        goal = (goal or "").strip()
        if not goal:
            raise ValueError("goal is required")
        graph = TaskGraph()
        lines = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", ln).strip()
                 for ln in goal.splitlines() if ln.strip()]
        steps = lines if len(lines) > 1 else [
            "Inspect context for: " + goal,
            "Execute: " + goal,
            "Verify result for: " + goal,
        ]
        previous = []
        total = len(steps[:12])
        for index, step in enumerate(steps[:12], start=1):
            if index == 1:
                action = "inspect"
            elif index == total and total > 1:
                action = "verify"
            else:
                action = "execute"
            task = GraphTask(name=step[:120], action=action,
                             params={"goal": step}, depends_on=list(previous))
            tid = graph.add(task)
            previous = [tid]
        return graph


class Executor:
    def __init__(self) -> None:
        self._actions: dict[str, Callable[..., Any]] = {
            "noop": lambda **_: {"ok": True},
            "echo": lambda text="", **_: {"ok": True, "text": text},
            "inspect": lambda goal="", **_: {"ok": True, "goal": goal,
                                             "note": "inspection recorded"},
            "execute": lambda goal="", **_: {"ok": True, "goal": goal,
                                             "executed": True},
            "verify": lambda goal="", **_: {"ok": True, "goal": goal,
                                            "verified": True},
        }
        self.trace: list[dict[str, Any]] = []

    def register(self, action: str, func: Callable[..., Any]) -> None:
        self._actions[str(action)] = func

    def run(self, task: GraphTask) -> Any:
        action = self._actions.get(task.action)
        if action is None:
            raise KeyError("unknown action: %s" % task.action)
        if task.action == "tool":
            from brain.tool_registry import run_tool
            tool = task.params.get("tool") or task.params.get("name")
            if not tool:
                raise ValueError("tool action needs params.tool")
            args = dict(task.params.get("args") or {})
            args.setdefault("query", task.params.get("goal", task.name))
            args.setdefault("text", task.params.get("goal", task.name))
            result = run_tool(tool, **args)
        else:
            result = action(**task.params)
        self.trace.append({"task": task.task_id, "action": task.action,
                           "ok": not (isinstance(result, Mapping)
                                      and result.get("ok") is False)})
        return result


class AgentLite:
    def __init__(self) -> None:
        self.planner = Planner()
        self.executor = Executor()
        self.trace: list[dict[str, Any]] = []

    def run(self, goal: str, max_tasks: int = 20) -> dict[str, Any]:
        graph = self.planner.plan(goal)
        outcome = graph.run(self.executor.run, max_tasks=max_tasks)
        self.trace.append({"goal": goal, "ok": outcome["ok"],
                           "runs": outcome["count"]})
        outcome["trace"] = list(self.trace)
        return outcome

    def reset(self) -> None:
        self.trace.clear()
        self.executor.trace.clear()
