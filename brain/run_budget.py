"""Bounded task orchestration for OKTIMAS (planning skill).

The agent may decompose a goal into steps, but every run must stay inside an
explicit budget: max steps, wall-clock seconds, tool calls and retries.  This
module provides the pieces and *enforces* them with a typed exception:

    Budget(max_steps=8, max_seconds=60, max_tool_calls=20)
    state = RunState(budget)
    runner = PlanRunner(state)
    runner.add_step("fetch", action="web.fetch")
    runner.add_step("summarise", action="llm.summarise", depends_on=("fetch",))
    runner.run(executor)          # dependency order, statuses, budget checks

    retry(fn, attempts=3)         # bounded exponential backoff, no bare loops

Nothing here calls a model; the executor is supplied by the caller so the module
is deterministic and testable.  No third-party dependency.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterable, List, Sequence, Tuple

__all__ = ["Budget", "BudgetExceeded", "RunState", "PlanStep", "PlanRunner",
           "retry", "tool_run_budget"]


class BudgetExceeded(RuntimeError):
    def __init__(self, reason: str, snapshot: Dict[str, Any] | None = None):
        super().__init__(reason)
        self.reason = reason
        self.snapshot = snapshot or {}


@dataclass
class Budget:
    max_steps: int = 20
    max_seconds: float = 120.0
    max_tool_calls: int = 40
    max_retries: int = 3

    def as_dict(self) -> Dict[str, Any]:
        return {"max_steps": self.max_steps, "max_seconds": self.max_seconds,
                "max_tool_calls": self.max_tool_calls,
                "max_retries": self.max_retries}


class RunState:
    """Mutable counters for one run, checked before every step."""

    def __init__(self, budget: Budget | None = None,
                 clock: Callable[[], float] = time.monotonic):
        self.budget = budget or Budget()
        self._clock = clock
        self.started = clock()
        self.steps = 0
        self.tool_calls = 0
        self.retries = 0

    def elapsed(self) -> float:
        return self._clock() - self.started

    def snapshot(self) -> Dict[str, Any]:
        return {"steps": self.steps, "tool_calls": self.tool_calls,
                "retries": self.retries, "elapsed_s": round(self.elapsed(), 3),
                "budget": self.budget.as_dict()}

    def check(self) -> None:
        if self.steps >= self.budget.max_steps:
            raise BudgetExceeded("step budget exhausted", self.snapshot())
        if self.elapsed() > self.budget.max_seconds:
            raise BudgetExceeded("time budget exhausted", self.snapshot())
        if self.tool_calls > self.budget.max_tool_calls:
            raise BudgetExceeded("tool-call budget exhausted", self.snapshot())

    def begin_step(self, name: str = "") -> Dict[str, Any]:
        self.check()
        self.steps += 1
        return {"step": self.steps, "name": name, **self.snapshot()}

    def add_tool_calls(self, count: int = 1) -> None:
        self.tool_calls += max(0, int(count))
        if self.tool_calls > self.budget.max_tool_calls:
            raise BudgetExceeded("tool-call budget exhausted", self.snapshot())


def retry(fn: Callable[[], Any], attempts: int = 3, base_delay: float = 0.05,
          max_delay: float = 1.0, retry_on: Tuple[type, ...] = (Exception,),
          sleep: Callable[[float], None] = time.sleep,
          state: RunState | None = None) -> Dict[str, Any]:
    """Run fn with bounded exponential backoff. Never loops past `attempts`."""
    attempts = max(1, min(int(attempts or 1), 10))
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            return {"ok": True, "value": fn(), "attempts": attempt}
        except retry_on as exc:  # noqa: BLE001 - retried by contract
            last_error = "%s: %s" % (type(exc).__name__, exc)
            if state is not None:
                state.retries += 1
            if attempt == attempts:
                break
            sleep(min(base_delay * (2 ** (attempt - 1)), max_delay))
    return {"ok": False, "error": last_error, "attempts": attempts}


@dataclass
class PlanStep:
    key: str
    action: str
    depends_on: Tuple[str, ...] = ()
    status: str = "pending"          # pending | running | done | failed | skipped
    result: Any = None
    error: str = ""


class PlanRunner:
    """Dependency-ordered step runner with per-step status and budget checks."""

    def __init__(self, state: RunState | None = None):
        self.state = state or RunState()
        self.steps: Dict[str, PlanStep] = {}

    def add_step(self, key: str, action: str = "",
                 depends_on: Iterable[str] = ()) -> PlanStep:
        if not key:
            raise ValueError("step key required")
        if key in self.steps:
            raise ValueError("duplicate step: %s" % key)
        step = PlanStep(key=key, action=action or key,
                        depends_on=tuple(depends_on))
        missing = [d for d in step.depends_on if d not in self.steps]
        if missing:
            raise ValueError("unknown dependency for %s: %s" % (key, missing))
        self.steps[key] = step
        return step

    def order(self) -> List[str]:
        """Topological order; raises ValueError on a cycle."""
        done: List[str] = []
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(key: str) -> None:
            if key in visited:
                return
            if key in visiting:
                raise ValueError("dependency cycle at %s" % key)
            visiting.add(key)
            for dep in self.steps[key].depends_on:
                visit(dep)
            visiting.discard(key)
            visited.add(key)
            done.append(key)

        for key in self.steps:
            visit(key)
        return done

    def run(self, executor: Callable[[PlanStep, RunState], Any]) -> Dict[str, Any]:
        """Execute every step once, in dependency order, inside the budget."""
        try:
            order = self.order()
        except ValueError as exc:
            return {"ok": False, "error": str(exc),
                    "steps": [self._step_dict(s) for s in self.steps.values()]}
        failed = None
        for key in order:
            step = self.steps[key]
            if failed is not None and any(d == failed for d in step.depends_on):
                step.status = "skipped"
                continue
            try:
                self.state.begin_step(key)
                step.status = "running"
                step.result = executor(step, self.state)
                step.status = "done"
            except BudgetExceeded as exc:
                step.status = "failed"
                step.error = exc.reason
                failed = key
                break
            except Exception as exc:  # noqa: BLE001 - a failing step is data
                step.status = "failed"
                step.error = "%s: %s" % (type(exc).__name__, exc)
                failed = key
        ok = failed is None
        return {"ok": ok, "failed_step": failed,
                "order": order, "state": self.state.snapshot(),
                "steps": [self._step_dict(s) for s in self.steps.values()]}

    @staticmethod
    def _step_dict(step: PlanStep) -> Dict[str, Any]:
        return {"key": step.key, "action": step.action,
                "depends_on": list(step.depends_on), "status": step.status,
                "error": step.error}


def tool_run_budget(action: str = "status", steps: str = "", max_steps: int = 8,
                    max_seconds: float = 60.0, max_tool_calls: int = 20) -> Dict[str, Any]:
    """Registry entry: status | plan (dry dependency order) | simulate."""
    act = str(action or "status").strip().lower()
    if act in ("status", "defaults"):
        return {"ok": True, "budget": Budget().as_dict()}
    budget = Budget(max_steps=int(max_steps), max_seconds=float(max_seconds),
                    max_tool_calls=int(max_tool_calls))
    runner = PlanRunner(RunState(budget))
    raw = steps.strip()
    if not raw:
        return {"ok": True, "budget": budget.as_dict(), "steps": [],
                "usage": "steps='a,b->a,c->a' or 'a;b:a'"}
    try:
        if ";" in raw:
            # "fetch;summarise:fetch" form
            for part in raw.split(";"):
                part = part.strip()
                if not part:
                    continue
                key, _, dep = part.partition(":")
                runner.add_step(key.strip(), key.strip(),
                                tuple(d.strip() for d in dep.split(",") if d.strip()))
        else:
            # "a,b->a,c->a,b" form
            for part in raw.split(","):
                part = part.strip()
                if not part:
                    continue
                key, _, dep = part.partition("->")
                runner.add_step(key.strip(), key.strip(),
                                tuple(d.strip() for d in dep.split(",") if d.strip()))
        order = runner.order()
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "budget": budget.as_dict()}
    if act == "plan":
        return {"ok": True, "budget": budget.as_dict(), "order": order,
                "steps": [runner._step_dict(s) for s in runner.steps.values()]}  # noqa: SLF001
    if act == "simulate":
        result = runner.run(lambda step, state: {"ran": step.key})
        result["budget"] = budget.as_dict()
        return result
    return {"ok": False, "error": "action: status | plan | simulate"}
