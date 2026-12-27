"""Native ROMA-style recursive agent.

Plan a goal into a task tree, execute leaves, verify every node, and return a
full trace. Independent implementation; no upstream code copied (the ROMA
repository declares Apache-2.0 in its README but ships no LICENSE file).
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, Mapping


def _now() -> float:
    return time.time()


@dataclass
class TaskNode:
    goal: str
    kind: str = "execute"          # plan | execute | verify
    depth: int = 0
    node_id: str = ""
    children: list["TaskNode"] = field(default_factory=list)
    status: str = "pending"        # pending | running | done | failed
    result: Any = None
    error: str = ""
    started_at: float = 0.0
    finished_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id, "goal": self.goal, "kind": self.kind,
            "depth": self.depth, "status": self.status, "result": self.result,
            "error": self.error,
            "ms": round((self.finished_at - self.started_at) * 1000, 3)
            if self.finished_at else 0,
            "children": [c.to_dict() for c in self.children],
        }


def _split_goal(goal: str) -> list[str]:
    text = (goal or "").strip()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    numbered = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", ln) for ln in lines]
    if len(numbered) > 1:
        return numbered[:8]
    parts = [p.strip() for p in re.split(r"\s*;\s*|\s+and then\s+", text, flags=re.I)
             if p.strip()]
    if len(parts) > 1:
        return parts[:8]
    return []


def plan(goal: str, max_depth: int = 2, breadth: int = 3) -> TaskNode:
    goal = (goal or "").strip()
    if not goal:
        raise ValueError("goal is required")
    root = TaskNode(goal=goal, kind="plan", depth=0, node_id="root")
    _expand(root, max_depth=max(0, int(max_depth)), breadth=max(1, int(breadth)),
            counter=[0])
    return root


def _expand(node: TaskNode, max_depth: int, breadth: int, counter: list[int]) -> None:
    if node.depth >= max_depth:
        node.kind = "execute"
        return
    parts = _split_goal(node.goal)
    if not parts:
        parts = [
            "Understand and inspect: " + node.goal,
            "Execute the core work: " + node.goal,
            "Verify the outcome: " + node.goal,
        ][:breadth]
    for part in parts[:breadth]:
        counter[0] += 1
        child = TaskNode(goal=part, kind="execute", depth=node.depth + 1,
                         node_id="node_%03d" % counter[0])
        node.children.append(child)
        _expand(child, max_depth, breadth, counter)


def _default_verify(node: TaskNode) -> tuple[bool, str]:
    if node.status == "failed":
        return False, node.error or "child failed"
    if node.result is None:
        return False, "empty result"
    if isinstance(node.result, Mapping) and node.result.get("ok") is False:
        return False, str(node.result.get("error", "result not ok"))
    if isinstance(node.result, str) and not node.result.strip():
        return False, "empty string result"
    return True, ""


def _call_executor(executor: Callable[..., Any], node: TaskNode) -> Any:
    try:
        return executor(node)
    except TypeError:
        return executor(node.goal)


def execute(node: TaskNode, executor: Callable[..., Any],
            verifier: Callable[[TaskNode], tuple[bool, str]] | None = None) -> TaskNode:
    verifier = verifier or _default_verify
    node.status = "running"
    node.started_at = _now()
    if node.children:
        for child in node.children:
            execute(child, executor, verifier)
        failed = [c for c in node.children if c.status == "failed"]
        if failed:
            node.status = "failed"
            node.error = "child failed: " + failed[0].node_id
            node.finished_at = _now()
            return node
        node.result = [c.result for c in node.children]
        ok, reason = verifier(node)
        node.status = "done" if ok else "failed"
        node.error = "" if ok else reason
        node.finished_at = _now()
        return node
    try:
        node.result = _call_executor(executor, node)
        ok, reason = verifier(node)
        node.status = "done" if ok else "failed"
        node.error = "" if ok else reason
    except Exception as exc:  # noqa: BLE001
        node.result = None
        node.status = "failed"
        node.error = "%s: %s" % (type(exc).__name__, exc)
    node.finished_at = _now()
    return node


def run(goal: str, executor: Callable[..., Any] | None = None,
        verifier: Callable[[TaskNode], tuple[bool, str]] | None = None,
        max_depth: int = 2, breadth: int = 3) -> dict[str, Any]:
    tree = plan(goal, max_depth=max_depth, breadth=breadth)
    if executor is None:
        return {"ok": True, "executed": False, "tree": tree.to_dict(),
                "note": "plan-only; pass an executor to run"}
    execute(tree, executor, verifier)
    return {"ok": tree.status == "done", "executed": True, "tree": tree.to_dict(),
            "nodes": _count(tree), "failed": _failed(tree)}


def _count(node: TaskNode) -> int:
    return 1 + sum(_count(c) for c in node.children)


def _failed(node: TaskNode) -> list[str]:
    out = [node.node_id] if node.status == "failed" else []
    for child in node.children:
        out.extend(_failed(child))
    return out


def tool_executor(tool_name: str, base_args: Mapping[str, Any] | None = None) -> Callable:
    """Adapter that executes every leaf through the OKTIMAS tool registry."""
    base = dict(base_args or {})

    def _exec(node: TaskNode) -> Any:
        from brain.tool_registry import run_tool
        args = dict(base)
        args.setdefault("query", node.goal)
        args.setdefault("text", node.goal)
        return run_tool(tool_name, **args)
    return _exec
