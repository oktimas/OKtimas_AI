"""Native AIOS-style Agent OS kernel for OKTIMAS.

Independent implementation of the Agent-OS architecture: a scheduler, memory
manager, tool manager, context manager and a syscall surface with an audit log.
No upstream code is copied (the AIOS repository's LICENSE file is empty).
"""
from __future__ import annotations

import heapq
import itertools
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping


def _now() -> float:
    return time.time()


@dataclass
class KernelTask:
    name: str
    action: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    priority: int = 5
    depends_on: list[str] = field(default_factory=list)
    task_id: str = ""
    status: str = "queued"          # queued | running | done | failed | blocked
    result: Any = None
    error: str = ""
    created_at: float = field(default_factory=_now)
    started_at: float = 0.0
    finished_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "task_id": self.task_id, "name": self.name, "action": self.action,
            "payload": self.payload, "priority": self.priority,
            "depends_on": list(self.depends_on), "status": self.status,
            "result": self.result, "error": self.error,
            "created_at": self.created_at, "started_at": self.started_at,
            "finished_at": self.finished_at,
        }


class MemoryManager:
    """Small deterministic key/value + token-overlap search store."""

    def __init__(self) -> None:
        self._items: dict[str, dict[str, Any]] = {}
        self._clock = 0

    def add(self, key: str, value: Any, metadata: Mapping[str, Any] | None = None) -> dict:
        key = str(key).strip()
        if not key:
            raise ValueError("memory key is required")
        self._clock += 1
        self._items[key] = {"key": key, "value": value, "metadata": dict(metadata or {}),
                            "seq": self._clock, "at": _now()}
        return {"ok": True, "key": key, "count": len(self._items)}

    def get(self, key: str) -> Any:
        item = self._items.get(str(key))
        return item["value"] if item else None

    def delete(self, key: str) -> bool:
        return self._items.pop(str(key), None) is not None

    def search(self, query: str, k: int = 5) -> list[dict[str, Any]]:
        terms = {t for t in str(query or "").lower().replace("_", " ").split() if len(t) > 1}
        if not terms:
            return []
        scored = []
        for item in self._items.values():
            haystack = (str(item["key"]) + " " + str(item["value"]) + " "
                        + str(item["metadata"])).lower()
            score = sum(1 for term in terms if term in haystack)
            if score:
                scored.append((score, item["seq"], item))
        scored.sort(key=lambda row: (-row[0], -row[1]))
        return [dict(item, score=score) for score, _, item in scored[:max(1, int(k))]]

    def stats(self) -> dict[str, Any]:
        return {"keys": len(self._items), "writes": self._clock}

    def clear(self) -> None:
        self._items.clear()
        self._clock = 0


class ToolManager:
    """Registry + validated invocation + audit trail."""

    def __init__(self) -> None:
        self._tools: dict[str, dict[str, Any]] = {}
        self.audit: list[dict[str, Any]] = []

    def register(self, name: str, func: Callable[..., Any], schema: Mapping | None = None,
                 description: str = "", risk: int = 0) -> dict:
        name = str(name).strip()
        if not name or not callable(func):
            raise ValueError("tool name and callable are required")
        self._tools[name] = {"name": name, "func": func, "schema": dict(schema or {}),
                             "description": description, "risk": int(risk)}
        return {"ok": True, "registered": name, "total": len(self._tools)}

    def unregister(self, name: str) -> bool:
        return self._tools.pop(str(name), None) is not None

    def list(self) -> list[dict[str, Any]]:
        return [{"name": t["name"], "description": t["description"], "risk": t["risk"]}
                for t in sorted(self._tools.values(), key=lambda x: x["name"])]

    def call(self, name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(str(name))
        if not tool:
            raise KeyError("unknown tool: %s" % name)
        started = _now()
        try:
            result = tool["func"](**kwargs)
            status = "ok"
        except Exception as exc:  # noqa: BLE001
            result = {"error": "%s: %s" % (type(exc).__name__, exc)}
            status = "error"
        self.audit.append({"tool": name, "args": sorted(kwargs), "status": status,
                           "ms": round((_now() - started) * 1000, 3)})
        return result


class ContextManager:
    """Per-agent context windows with deterministic trimming."""

    def __init__(self) -> None:
        self._contexts: dict[str, list[dict[str, Any]]] = {}

    def set(self, agent_id: str, messages: Iterable[Mapping[str, Any]],
            max_chars: int = 16000) -> dict:
        msgs = [dict(m) for m in messages]
        trimmed = self._trim(msgs, max_chars)
        self._contexts[str(agent_id)] = trimmed
        return {"ok": True, "agent": agent_id, "messages": len(trimmed),
                "chars": sum(len(str(m.get("content", ""))) for m in trimmed)}

    def get(self, agent_id: str) -> list[dict[str, Any]]:
        return [dict(m) for m in self._contexts.get(str(agent_id), [])]

    def append(self, agent_id: str, message: Mapping[str, Any],
               max_chars: int = 16000) -> dict:
        current = self._contexts.setdefault(str(agent_id), [])
        current.append(dict(message))
        self._contexts[str(agent_id)] = self._trim(current, max_chars)
        return {"ok": True, "agent": agent_id, "messages": len(self._contexts[str(agent_id)])}

    @staticmethod
    def _trim(messages: list[dict[str, Any]], max_chars: int) -> list[dict[str, Any]]:
        budget = max(1000, int(max_chars))
        total = sum(len(str(m.get("content", ""))) for m in messages)
        if total <= budget:
            return messages
        system = [m for m in messages if m.get("role") == "system"][:1]
        rest = [m for m in messages if m not in system]
        kept = []
        for message in reversed(rest):
            size = len(str(message.get("content", "")))
            if total <= budget:
                break
            if kept and total - size < budget // 2:
                break
            kept.append(message)
            total -= size
        return system + list(reversed(kept))

    def clear(self, agent_id: str | None = None) -> None:
        if agent_id is None:
            self._contexts.clear()
        else:
            self._contexts.pop(str(agent_id), None)


class Scheduler:
    """Priority + dependency aware task scheduler."""

    def __init__(self, tools: ToolManager) -> None:
        self.tools = tools
        self._tasks: dict[str, KernelTask] = {}
        self._heap: list[tuple[int, int, str]] = []
        self._counter = itertools.count()
        self.audit: list[dict[str, Any]] = []

    def submit(self, task: KernelTask) -> dict:
        if not task.task_id:
            task.task_id = "task_%03d" % (next(self._counter) + 1)
        if task.task_id in self._tasks:
            raise ValueError("duplicate task id: %s" % task.task_id)
        self._tasks[task.task_id] = task
        heapq.heappush(self._heap, (-int(task.priority), next(self._counter), task.task_id))
        return {"ok": True, "task": task.to_dict()}

    def _deps_done(self, task: KernelTask) -> bool:
        return all(self._tasks.get(dep) and self._tasks[dep].status == "done"
                   for dep in task.depends_on)

    def ready(self) -> list[KernelTask]:
        out = []
        for task in self._tasks.values():
            if task.status == "queued" and self._deps_done(task):
                out.append(task)
        out.sort(key=lambda t: (-t.priority, t.created_at))
        return out

    def run_next(self) -> dict[str, Any] | None:
        ready = self.ready()
        if not ready:
            return None
        task = ready[0]
        task.status = "running"
        task.started_at = _now()
        try:
            if task.action == "tool":
                result = self.tools.call(str(task.payload.get("tool", "")),
                                         **dict(task.payload.get("args") or {}))
            elif task.action == "python":
                func = task.payload.get("func")
                if not callable(func):
                    raise ValueError("python task needs a callable func")
                result = func(**dict(task.payload.get("kwargs") or {}))
            elif task.action == "noop":
                result = {"ok": True}
            else:
                raise ValueError("unknown task action: %s" % task.action)
            task.result = result
            task.status = "done"
        except Exception as exc:  # noqa: BLE001
            task.error = "%s: %s" % (type(exc).__name__, exc)
            task.status = "failed"
            result = {"error": task.error}
        task.finished_at = _now()
        self.audit.append({"task": task.task_id, "status": task.status,
                           "ms": round((task.finished_at - task.started_at) * 1000, 3)})
        return {"task": task.to_dict(), "result": result}

    def run_all(self, max_tasks: int = 100) -> dict[str, Any]:
        runs = []
        for _ in range(max(1, int(max_tasks))):
            outcome = self.run_next()
            if outcome is None:
                break
            runs.append(outcome)
        blocked = [t.to_dict() for t in self._tasks.values() if t.status == "queued"]
        return {"ok": True, "runs": runs, "count": len(runs),
                "blocked": blocked, "status": self.status()}

    def status(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for task in self._tasks.values():
            counts[task.status] = counts.get(task.status, 0) + 1
        return {"tasks": len(self._tasks), "counts": counts,
                "ready": len(self.ready())}

    def clear(self) -> None:
        self._tasks.clear()
        self._heap.clear()
        self.audit.clear()


class AgentOS:
    """The syscall surface over all kernel managers."""

    def __init__(self) -> None:
        self.memory = MemoryManager()
        self.tools = ToolManager()
        self.context = ContextManager()
        self.scheduler = Scheduler(self.tools)
        self.audit: list[dict[str, Any]] = []

    def syscall(self, agent_id: str, operation: str, **kwargs: Any) -> Any:
        op = (operation or "").strip().lower()
        started = _now()
        try:
            if op in ("memory.add", "mem_add"):
                result = self.memory.add(kwargs["key"], kwargs.get("value"),
                                         kwargs.get("metadata"))
            elif op in ("memory.get", "mem_get"):
                result = {"ok": True, "value": self.memory.get(kwargs["key"])}
            elif op in ("memory.search", "mem_search"):
                result = {"ok": True, "results": self.memory.search(
                    kwargs.get("query", ""), kwargs.get("k", 5))}
            elif op in ("tool.call", "call"):
                result = self.tools.call(kwargs["tool"], **dict(kwargs.get("args") or {}))
            elif op in ("tool.list", "tools"):
                result = {"ok": True, "tools": self.tools.list()}
            elif op in ("context.set",):
                result = self.context.set(kwargs["agent_id"] if "agent_id" in kwargs
                                          else agent_id, kwargs.get("messages") or [],
                                          kwargs.get("max_chars", 16000))
            elif op in ("context.get",):
                result = {"ok": True, "messages": self.context.get(
                    kwargs.get("agent_id", agent_id))}
            elif op in ("scheduler.submit", "submit"):
                result = self.scheduler.submit(KernelTask(
                    name=kwargs.get("name", "task"), action=kwargs.get("action", "noop"),
                    payload=dict(kwargs.get("payload") or {}),
                    priority=kwargs.get("priority", 5),
                    depends_on=list(kwargs.get("depends_on") or []),
                    task_id=kwargs.get("task_id", "")))
            elif op in ("scheduler.run", "run"):
                result = self.scheduler.run_all(kwargs.get("max_tasks", 100))
            elif op in ("kernel.status", "status"):
                result = {"ok": True, "memory": self.memory.stats(),
                          "tools": len(self.tools.list()),
                          "contexts": len(self.context._contexts),
                          "scheduler": self.scheduler.status()}
            else:
                result = {"ok": False, "error": "unknown syscall: %s" % operation}
        except Exception as exc:  # noqa: BLE001
            result = {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}
        self.audit.append({"agent": agent_id, "op": op,
                           "ok": bool(result.get("ok", True)) if isinstance(result, Mapping) else True,
                           "ms": round((_now() - started) * 1000, 3)})
        return result

    def reset(self) -> None:
        self.memory.clear()
        self.context.clear()
        self.scheduler.clear()
        self.tools = ToolManager()
        self.audit.clear()
