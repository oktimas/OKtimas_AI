"""Deep Agents adapter for OKTIMAS.

Uses the upstream `deepagents` package when installed (through the existing
brain.deep_agents_layer). Always ships a native plan/delegate/virtual-FS
fallback so the capability is available offline and in tests.
"""
from __future__ import annotations

import importlib.util
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping


def _now() -> float:
    return time.time()


def available() -> bool:
    try:
        return importlib.util.find_spec("deepagents") is not None
    except Exception:  # noqa: BLE001
        return False


def upstream_info() -> dict[str, Any]:
    installed = available()
    version = ""
    if installed:
        try:
            from importlib import metadata
            version = metadata.version("deepagents")
        except Exception:  # noqa: BLE001
            version = "unknown"
    return {"ok": True, "package": "deepagents", "installed": installed,
            "version": version,
            "bridge": "brain.deep_agents_layer",
            "fallback": "brain.model_hub.agents.deepagents_native"}


class VirtualFS:
    """In-memory virtual filesystem used by the native deep-agent harness."""

    def __init__(self) -> None:
        self._files: dict[str, str] = {}

    @staticmethod
    def _clean(path: str) -> str:
        path = str(path or "").replace("\\", "/").strip("/")
        if not path or ".." in path.split("/"):
            raise ValueError("invalid virtual path")
        return path

    def write(self, path: str, content: str) -> dict[str, Any]:
        key = self._clean(path)
        self._files[key] = str(content)
        return {"ok": True, "path": key, "chars": len(self._files[key])}

    def read(self, path: str) -> dict[str, Any]:
        key = self._clean(path)
        if key not in self._files:
            return {"ok": False, "error": "not found: %s" % key}
        return {"ok": True, "path": key, "content": self._files[key]}

    def list(self, prefix: str = "") -> dict[str, Any]:
        prefix = self._clean(prefix) if prefix else ""
        keys = sorted(k for k in self._files if not prefix or k.startswith(prefix))
        return {"ok": True, "files": [{"path": k, "chars": len(self._files[k])}
                                      for k in keys], "count": len(keys)}

    def delete(self, path: str) -> dict[str, Any]:
        key = self._clean(path)
        return {"ok": self._files.pop(key, None) is not None, "path": key}

    def clear(self) -> None:
        self._files.clear()


@dataclass
class Subtask:
    goal: str
    task_id: str = ""
    status: str = "pending"
    result: Any = None
    error: str = ""
    started_at: float = 0.0
    finished_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {"task_id": self.task_id, "goal": self.goal, "status": self.status,
                "result": self.result, "error": self.error,
                "ms": round((self.finished_at - self.started_at) * 1000, 3)
                if self.finished_at else 0}


class TaskQueue:
    def __init__(self) -> None:
        self._items: list[Subtask] = []

    def submit(self, goal: str) -> Subtask:
        task = Subtask(goal=goal, task_id="sub_%03d" % (len(self._items) + 1))
        self._items.append(task)
        return task

    def next(self) -> Subtask | None:
        for task in self._items:
            if task.status == "pending":
                return task
        return None

    def all(self) -> list[Subtask]:
        return list(self._items)

    def clear(self) -> None:
        self._items.clear()


class PlanDelegateAgent:
    """Native harness: plan -> delegate -> verify, with a virtual filesystem."""

    def __init__(self) -> None:
        self.fs = VirtualFS()
        self.queue = TaskQueue()
        self.trace: list[dict[str, Any]] = []

    @staticmethod
    def plan(goal: str) -> list[str]:
        goal = (goal or "").strip()
        if not goal:
            raise ValueError("goal is required")
        lines = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", ln).strip()
                 for ln in goal.splitlines() if ln.strip()]
        if len(lines) > 1:
            return lines[:8]
        parts = [p.strip() for p in re.split(r"\s+and then\s+|\s*;\s*", goal, flags=re.I)
                 if p.strip()]
        if len(parts) > 1:
            return parts[:8]
        return ["Inspect: " + goal, "Execute: " + goal, "Verify: " + goal]

    def run(self, goal: str, executor: Callable[[Subtask], Any] | None = None,
            max_steps: int = 8) -> dict[str, Any]:
        steps = self.plan(goal)
        tasks = [self.queue.submit(step) for step in steps]
        if executor is None:
            return {"ok": True, "executed": False, "plan": [t.to_dict() for t in tasks],
                    "note": "plan-only; pass an executor to run"}
        for task in tasks[:max(1, int(max_steps))]:
            task.status = "running"
            task.started_at = _now()
            try:
                task.result = executor(task)
                task.status = "done"
            except Exception as exc:  # noqa: BLE001
                task.error = "%s: %s" % (type(exc).__name__, exc)
                task.status = "failed"
            task.finished_at = _now()
            self.trace.append({"task": task.task_id, "status": task.status})
        return {"ok": all(t.status == "done" for t in tasks), "executed": True,
                "tasks": [t.to_dict() for t in tasks], "trace": list(self.trace)}

    def reset(self) -> None:
        self.fs.clear()
        self.queue.clear()
        self.trace.clear()


def tool_executor(tool_name: str, base_args: Mapping[str, Any] | None = None) -> Callable:
    base = dict(base_args or {})

    def _exec(task: Subtask) -> Any:
        from brain.tool_registry import run_tool
        args = dict(base)
        args.setdefault("query", task.goal)
        args.setdefault("text", task.goal)
        return run_tool(tool_name, **args)
    return _exec


def tool_deepagents(op: str = "status", goal: str = "", text: str = "",
                    path: str = "", content: str = "", prefix: str = "",
                    tool: str = "", args: Any = None) -> dict[str, Any]:
    """One dispatcher for the deepagents tool entry."""
    import json
    agent = _AGENT
    operation = (op or "status").strip().lower()
    try:
        if operation in ("status", "info", "check"):
            return {"ok": True, "upstream": upstream_info(),
                    "native": {"virtual_fs": len(agent.fs.list()["files"]),
                               "queued": len(agent.queue.all())}}
        if operation in ("plan", "decompose"):
            steps = agent.plan(goal or text)
            return {"ok": True, "plan": [{"index": i + 1, "goal": s}
                                         for i, s in enumerate(steps)]}
        if operation in ("run", "execute"):
            base = args
            if isinstance(base, str):
                base = json.loads(base) if base.strip() else {}
            executor = tool_executor(tool, base) if tool else None
            return agent.run(goal or text, executor=executor)
        if operation in ("fs_write", "write"):
            return agent.fs.write(path, content)
        if operation in ("fs_read", "read"):
            return agent.fs.read(path)
        if operation in ("fs_list", "list", "ls"):
            return agent.fs.list(prefix)
        if operation in ("fs_delete", "delete", "rm"):
            return agent.fs.delete(path)
        if operation in ("reset", "clear"):
            agent.reset()
            return {"ok": True, "reset": True}
        return {"ok": False, "error": "unknown op: %s" % op,
                "ops": ["status", "plan", "run", "fs_write", "fs_read", "fs_list",
                        "fs_delete", "reset"]}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc), "op": operation}


_AGENT = PlanDelegateAgent()
