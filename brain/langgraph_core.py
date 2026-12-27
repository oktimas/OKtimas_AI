"""LangGraph Core Layer — brain/langgraph_core.py

Feature adopted: langchain-ai/langgraph (**MIT**, LICENSE verbatim + ORIGIN.md
in `external/langgraph/`). Gap-check: OKtimas mein `langgraph_integration.py`
(optional SDK adapters) aur `langgraph_workflow.py` (durable approval graph)
pehle se hain — par **stdlib-only generic graph core** missing tha.

Native house port (offline, no SDK dependency):

  * StateGraph — nodes, static edges, conditional edges, START/END, reducers
  * CompiledGraph.invoke / stream (values|updates) / get_state / update_state
  * Checkpointer — thread_id scoped JSON state (MemorySaver parity)
  * interrupt() + Command(resume=...) — human-in-the-loop pause/resume
  * Send(target, arg) — parallel fan-out with reducer merge
  * Subgraph as node; RetryPolicy with exponential backoff
  * tool bridge + command dispatcher + redacted audit
"""
from __future__ import annotations

import json
import operator
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/langchain-ai/langgraph"
LICENSE = "MIT"

START = "__start__"
END = "__end__"
INTERRUPT_KEY = "__interrupt__"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "langgraph_core_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "langgraph_core_audit.jsonl"

MAX_STEPS = 100
MAX_STATE = 200_000

_USAGE = ("lgcore: check | stats | graphs | demo <input> | "
          "stream <input> | interrupt_demo | threads | audit [n]")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGGRAPH_CORE_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGGRAPH_CORE_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "threads": {}, "graphs": {}}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="langgraph_core", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# control primitives
# ─────────────────────────────────────────────────────────────────────────────
class GraphInterrupt(Exception):
    def __init__(self, payload: Any = None) -> None:
        super().__init__("graph interrupted")
        self.payload = payload


def interrupt(payload: Any = None) -> Any:
    """Pause the graph (LangGraph `interrupt`). Resume value arrives via
    Command(resume=...) on the next invocation."""
    raise GraphInterrupt(payload)


@dataclass
class Send:
    """Parallel fan-out instruction (LangGraph `Send`)."""
    target: str
    arg: Any


@dataclass
class Command:
    """Resume control (LangGraph `Command`)."""
    resume: Any = None
    update: Optional[Dict[str, Any]] = None


@dataclass
class RetryPolicy:
    max_attempts: int = 3
    initial_interval: float = 0.0
    backoff_factor: float = 2.0


class Checkpointer:
    """Thread-scoped JSON state store (MemorySaver parity, local-persistent)."""
    def __init__(self, path: Optional[Path] = None) -> None:
        self.path = path or state_path()

    def _read(self) -> Dict[str, Any]:
        try:
            s = json.loads(self.path.read_text(encoding="utf-8"))
            return s if isinstance(s, dict) else _blank()
        except Exception:
            return _blank()

    def _write(self, s: Dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, self.path)

    def put(self, thread_id: str, state: Dict[str, Any], node: str = "") -> None:
        s = self._read()
        s["threads"].setdefault(thread_id, {
            "created": time.time(), "state": {}, "next": START, "updates": []})
        row = s["threads"][thread_id]
        row["state"] = state
        row["next"] = node
        row["updated"] = time.time()
        row["updates"].append({"ts": time.time(), "node": node,
                               "state": str(state)[:500]})
        row["updates"] = row["updates"][-50:]
        self._write(s)

    def get(self, thread_id: str) -> Dict[str, Any]:
        return self._read()["threads"].get(thread_id, {})

    def list(self) -> List[str]:
        return sorted(self._read()["threads"])

    def clear(self, thread_id: str) -> bool:
        s = self._read()
        existed = s["threads"].pop(thread_id, None) is not None
        if existed:
            self._write(s)
        return existed


# ─────────────────────────────────────────────────────────────────────────────
# graph
# ─────────────────────────────────────────────────────────────────────────────
class StateGraph:
    """Mutable graph builder (LangGraph StateGraph shape)."""
    def __init__(self, reducers: Optional[Dict[str, Callable]] = None,
                 name: str = "Graph") -> None:
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self.edges: Dict[str, List[str]] = {}
        self.conditionals: Dict[str, Dict[str, Any]] = {}
        self.reducers = dict(reducers or {})
        self.entry = START
        self.name = name

    def add_node(self, name: str, fn: Callable[[Dict[str, Any]], Any],
                 retry: Optional[RetryPolicy] = None) -> "StateGraph":
        self.nodes[str(name)] = {"fn": fn, "retry": retry}
        return self

    def add_edge(self, source: str, target: str) -> "StateGraph":
        self.edges.setdefault(source, []).append(target)
        return self

    def add_conditional_edges(self, source: str,
                              router: Callable[[Dict[str, Any]], str],
                              path_map: Optional[Dict[str, str]] = None) -> "StateGraph":
        self.conditionals[source] = {"router": router, "map": path_map or {}}
        return self

    def set_entry_point(self, node: str) -> "StateGraph":
        self.entry = node
        return self

    def set_finish_point(self, node: str) -> "StateGraph":
        self.add_edge(node, END)
        return self

    def compile(self, checkpointer: Optional[Checkpointer] = None,
                interrupt_before: Optional[List[str]] = None,
                interrupt_after: Optional[List[str]] = None) -> "CompiledGraph":
        return CompiledGraph(self, checkpointer, interrupt_before or [],
                             interrupt_after or [])


def _merge(state: Dict[str, Any], delta: Any,
           reducers: Dict[str, Callable]) -> Dict[str, Any]:
    out = dict(state)
    if isinstance(delta, Command) or (isinstance(delta, dict) and "resume" in delta
                                      and len(delta) == 1):
        return out
    if isinstance(delta, dict):
        for k, v in delta.items():
            reducer = reducers.get(k)
            if reducer is not None:
                out[k] = reducer(out.get(k, [] if isinstance(v, list) else 0), v)
            else:
                out[k] = v
    elif isinstance(delta, list):
        existing = list(out.get("messages", []))
        out["messages"] = existing + [str(x) for x in delta]
    return out


def _run_node(spec: Dict[str, Any], arg: Any,
              reducers: Dict[str, Callable]) -> Any:
    fn = spec["fn"]
    retry = spec.get("retry")
    attempts = int(getattr(retry, "max_attempts", 1)) if retry else 1
    interval = float(getattr(retry, "initial_interval", 0.0)) if retry else 0.0
    backoff = float(getattr(retry, "backoff_factor", 2.0)) if retry else 2.0
    last = None
    for attempt in range(max(1, attempts)):
        try:
            return fn(arg)  # invoke() applies the merge exactly once
        except GraphInterrupt:
            raise
        except Exception as exc:
            last = exc
            if attempt < attempts - 1 and interval:
                time.sleep(min(interval * (backoff ** attempt), 2.0))
    raise last  # type: ignore[misc]


class CompiledGraph:
    """Runnable compiled graph with checkpointing + interrupts."""
    def __init__(self, builder: StateGraph,
                 checkpointer: Optional[Checkpointer],
                 interrupt_before: List[str], interrupt_after: List[str]) -> None:
        self.builder = builder
        self.checkpointer = checkpointer or Checkpointer()
        self.interrupt_before = interrupt_before
        self.interrupt_after = interrupt_after

    def invoke(self, state: Any, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        cfg = dict(config or {})
        thread = str(cfg.get("thread_id", "default"))
        resume = None
        resume_node = None
        if isinstance(state, Command):
            resume = state.resume
            update = state.update
            saved = self.checkpointer.get(thread)
            resume_node = saved.get("next")
            state = dict(saved.get("state", {}))
            if update:
                state = _merge(state, update, self.builder.reducers)
        elif state is None:
            state = dict(self.checkpointer.get(thread).get("state", {}))
        if not isinstance(state, dict):
            state = {"input": state}
        state = dict(state)
        state.pop(INTERRUPT_KEY, None)
        if resume is not None:
            state["resume"] = resume

        node = self.builder.entry
        if node == START:
            node = self._next(state, START)  # virtual START node
        steps = 0
        while node != END and steps < MAX_STEPS:
            steps += 1
            if resume is not None and node == resume_node:
                resume = None  # consumed — sleep-walk past the interrupted node
                node = self._next(state, node)
                continue
            if node in self.interrupt_before and resume is None:
                self.checkpointer.put(thread, state, node)
                state[INTERRUPT_KEY] = [{"node": node, "payload": "before"}]
                _audit("interrupt", {"thread": thread, "node": node})
                return state
            spec = self.builder.nodes.get(node)
            if spec is None:
                raise ValueError("unknown node: " + node)
            try:
                result = _run_node(spec, state, self.builder.reducers)
            except GraphInterrupt as gi:
                self.checkpointer.put(thread, state, node)
                state[INTERRUPT_KEY] = [{"node": node, "payload": gi.payload}]
                _audit("interrupt", {"thread": thread, "node": node})
                return state
            sends: List[Send] = []
            if isinstance(result, list) and all(isinstance(x, Send) for x in result):
                sends = result  # fan-out instruction, never stored in state
            elif isinstance(result, dict):
                state = _merge(state, result, self.builder.reducers)
            else:
                state = {"result": result}
            state.pop("resume", None)
            if node in self.interrupt_after:
                self.checkpointer.put(thread, state, node)
                state[INTERRUPT_KEY] = [{"node": node, "payload": "after"}]
                return state


            if sends:
                self.checkpointer.put(thread, state, node)
                for s in sends:
                    child = dict(state)
                    if s.target in self.builder.nodes:
                        sub = _run_node(self.builder.nodes[s.target], s.arg,
                                        self.builder.reducers)
                        if isinstance(sub, dict):
                            state = _merge(state, sub, self.builder.reducers)
                self.checkpointer.put(thread, state, node)
                node = self._next(state, node)
                continue
            self.checkpointer.put(thread, state, node)
            node = self._next(state, node)
        self.checkpointer.put(thread, state, END)
        _audit("invoke", {"thread": thread, "node": node, "steps": steps})
        return state

    def _next(self, state: Dict[str, Any], current: str) -> str:
        if current in self.builder.conditionals:
            cond = self.builder.conditionals[current]
            target = cond["router"](state)
            return cond["map"].get(target, target)
        edges = self.builder.edges.get(current, [])
        return edges[0] if edges else END

    def stream(self, state: Any, config: Optional[Dict[str, Any]] = None,
               mode: str = "values") -> Iterator[Any]:
        cfg = dict(config or {})
        thread = str(cfg.get("thread_id", "stream"))
        if mode == "updates":
            node = self.builder.entry
            if node == START:
                node = self._next({"input": state} if not isinstance(state, dict)
                                  else state, START)
            steps = 0
            cur = dict(state) if isinstance(state, dict) else {"input": state}
            while node != END and steps < MAX_STEPS:
                steps += 1
                spec = self.builder.nodes.get(node)
                if spec is None:
                    break
                result = _run_node(spec, cur, self.builder.reducers)
                yield {node: result}
                cur = _merge(cur, result, self.builder.reducers) if isinstance(
                    result, dict) else {"result": result}
                node = self._next(cur, node)
            return
        yield self.invoke(state, cfg)

    def get_state(self, config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        thread = str((config or {}).get("thread_id", "default"))
        return self.checkpointer.get(thread)

    def update_state(self, config: Optional[Dict[str, Any]],
                     values: Dict[str, Any]) -> Dict[str, Any]:
        thread = str((config or {}).get("thread_id", "default"))
        row = self.checkpointer.get(thread)
        merged = _merge(dict(row.get("state", {})), values, self.builder.reducers)
        self.checkpointer.put(thread, merged, row.get("next", START))
        return {"ok": True, "thread": thread, "state": merged}


# ─────────────────────────────────────────────────────────────────────────────
# demo graph + bridges
# ─────────────────────────────────────────────────────────────────────────────
def demo_graph(checkpointer: Optional[Checkpointer] = None) -> CompiledGraph:
    """Echo -> Upper -> route (short/long) -> END, with list reducer."""
    g = StateGraph({"messages": operator.add})
    g.add_node("echo", lambda s: {"text": str(s.get("input", ""))})
    g.add_node("upper", lambda s: {"text": str(s.get("text", "")).upper()})
    g.add_node("short", lambda s: {"verdict": "short"})
    g.add_node("long", lambda s: {"verdict": "long"})
    g.add_edge(START, "echo")
    g.add_edge("echo", "upper")
    g.add_conditional_edges(
        "upper", lambda s: "long" if len(str(s.get("text", ""))) > 8 else "short",
        {"long": "long", "short": "short"})
    g.add_edge("short", END)
    g.add_edge("long", END)
    return g.compile(checkpointer=checkpointer)


def interrupt_graph(checkpointer: Optional[Checkpointer] = None) -> CompiledGraph:
    g = StateGraph()
    g.add_node("gate", lambda s: interrupt({"question": "Approve?"}))
    g.add_node("done", lambda s: {"approved": True})
    g.add_edge(START, "gate")
    g.add_edge("gate", "done")
    g.add_edge("done", END)
    return g.compile(checkpointer=checkpointer)


def stats() -> Dict[str, Any]:
    s = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "threads": len(s["threads"]), "graphs": len(s["graphs"]),
            "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return (f"🧠 LANGGRAPH CORE {VERSION} [{LICENSE}]\n"
            f"   threads={g['threads']} graphs={g['graphs']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def tool_langgraph_core(op: str = "check", text: str = "",
                        thread: str = "default", limit: int = 5) -> str:
    """Registry tool `langgraph_core` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "graphs":
            return json.dumps({"demo": ["echo", "upper", "short", "long"],
                               "interrupt": ["gate", "done"]},
                              indent=2, ensure_ascii=False)
        if o == "demo":
            r = demo_graph().invoke({"input": text}, {"thread_id": thread})
            return "✅ " + json.dumps(r, ensure_ascii=False)
        if o == "stream":
            rows = list(demo_graph().stream({"input": text},
                                             {"thread_id": thread}))[:limit]
            return "✅ " + json.dumps(rows, ensure_ascii=False, default=str)[:8000]
        if o == "interrupt_demo":
            g = interrupt_graph()
            paused = g.invoke({"input": text}, {"thread_id": thread})
            resumed = g.invoke(Command(resume=True), {"thread_id": thread})
            return "✅ " + json.dumps({"paused": paused, "resumed": resumed},
                                      ensure_ascii=False, default=str)
        if o == "threads":
            return json.dumps(Checkpointer().list(), indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(limit, 100)):]
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ langgraph_core %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_langgraph_core_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() != "lgcore":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_langgraph_core("stats")
    if sub == "graphs":
        return tool_langgraph_core("graphs")
    if sub == "demo":
        return tool_langgraph_core("demo", text=rest, thread=extra or "default")
    if sub == "stream":
        return tool_langgraph_core("stream", text=rest, thread=extra or "default")
    if sub == "interrupt_demo":
        return tool_langgraph_core("interrupt_demo", text=rest,
                                   thread=extra or "default")
    if sub == "threads":
        return tool_langgraph_core("threads")
    if sub == "audit":
        return tool_langgraph_core("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
