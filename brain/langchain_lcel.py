"""LangChain LCEL Layer — brain/langchain_lcel.py

Feature adopted: langchain-ai/langchain (**MIT**, LICENSE verbatim +
ORIGIN.md in `external/langchain/`). Gap-check: OKtimas ke existing
`brain/langchain_layer.py` mein templates/chains/ReAct/tools/memory/parsers/
retrieval hain — par **LCEL (Runnable protocol)** missing tha. Ye module us
gap ko bharti hai bina existing plumbing duplicate kiye.

Native house port (stdlib-only, offline):

  * Runnable base — invoke / batch / stream / pipe (| operator)
  * RunnableLambda / RunnablePassthrough / RunnableParallel / RunnableSequence
  * StrOutputParser / JsonOutputParser / ListOutputParser
  * CallbackManager — on_chain_start/end/error + redacted audit
  * pipeline spec (JSON) se graph banana + registry (register/run/list)
  * reuse: existing `langchain_layer.chain_run` / `template_render` se
    Runnable banane ke helpers

Commands (`lcel ...`): check | ops | pipelines | register <name> <json>
| run <name> <input> | demo <input> | stream <input> | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/langchain-ai/langchain"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "langchain_lcel_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "langchain_lcel_audit.jsonl"

MAX_INPUT = 100_000

_USAGE = ("lcel: check | ops | pipelines | register <name> <json> | "
          "run <name> <input> | demo <input> | stream <input> | audit [n]")

_OPS: Dict[str, Callable[[str], str]] = {
    "upper": lambda s: str(s).upper(),
    "lower": lambda s: str(s).lower(),
    "reverse": lambda s: str(s)[::-1],
    "length": lambda s: str(len(str(s))),
    "echo": lambda s: str(s),
    "strip": lambda s: str(s).strip(),
    "title": lambda s: str(s).title(),
    "words": lambda s: str(len(str(s).split())),
    "prefix": lambda s: ">> " + str(s),
    "suffix": lambda s: str(s) + " <<",
}


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LCEL_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LCEL_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "pipelines": {}}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    s.setdefault("pipelines", {})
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
            tool="lcel", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


# ─────────────────────────────────────────────────────────────────────────────
# callbacks
# ─────────────────────────────────────────────────────────────────────────────
class CallbackManager:
    """Minimal LangChain-style callbacks (no network/LLM), audit-backed."""
    def __init__(self, audit: bool = True) -> None:
        self.audit = audit
        self.events: List[Dict[str, Any]] = []

    def emit(self, event: str, name: str, **kw: Any) -> None:
        row = {"event": event, "name": name, "ts": time.time(), **kw}
        self.events.append(row)
        if self.audit:
            _audit(event, {"name": name, **{k: str(v)[:200] for k, v in kw.items()}})

    def on_chain_start(self, name: str, **kw: Any) -> None:
        self.emit("on_chain_start", name, **kw)

    def on_chain_end(self, name: str, **kw: Any) -> None:
        self.emit("on_chain_end", name, **kw)

    def on_chain_error(self, name: str, error: str = "") -> None:
        self.emit("on_chain_error", name, error=error[:200])

    def on_tool_start(self, name: str, **kw: Any) -> None:
        self.emit("on_tool_start", name, **kw)

    def on_tool_end(self, name: str, **kw: Any) -> None:
        self.emit("on_tool_end", name, **kw)


# ─────────────────────────────────────────────────────────────────────────────
# Runnable protocol
# ─────────────────────────────────────────────────────────────────────────────
class Runnable:
    """Base runnable: invoke / batch / stream / pipe (LCEL `|`)."""
    name: str = "Runnable"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        raise NotImplementedError

    def batch(self, inputs: List[Any],
              config: Optional[Dict[str, Any]] = None) -> List[Any]:
        return [self.invoke(i, config) for i in inputs]

    def stream(self, input: Any,
               config: Optional[Dict[str, Any]] = None) -> Iterator[Any]:
        out = self.invoke(input, config)
        if isinstance(out, str):
            words = out.split(" ")
            for i, w in enumerate(words):
                yield w + (" " if i < len(words) - 1 else "")
        else:
            yield out

    def pipe(self, other: "Runnable") -> "RunnableSequence":
        return RunnableSequence([self, other])

    __or__ = pipe

    def with_config(self, **cfg: Any) -> "RunnableWithConfig":
        return RunnableWithConfig(self, cfg)

    def _process(self, input: Any, config: Optional[Dict[str, Any]]) -> Any:
        cb = (config or {}).get("callbacks")
        if isinstance(cb, CallbackManager):
            cb.on_chain_start(self.name)
        try:
            out = self.invoke(input, config)
        except Exception as exc:
            if isinstance(cb, CallbackManager):
                cb.on_chain_error(self.name, str(exc))
            raise
        if isinstance(cb, CallbackManager):
            cb.on_chain_end(self.name, output=str(out)[:120])
        return out


class RunnableWithConfig(Runnable):
    def __init__(self, wrapped: Runnable, cfg: Dict[str, Any]) -> None:
        self.wrapped = wrapped
        self.cfg = cfg
        self.name = "WithConfig(" + wrapped.name + ")"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        merged = dict(self.cfg)
        merged.update(config or {})
        return self.wrapped._process(input, merged)


class RunnableLambda(Runnable):
    def __init__(self, fn: Callable[[Any], Any],
                 name: str = "Lambda") -> None:
        self.fn = fn
        self.name = name

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        return self.fn(input)


class RunnablePassthrough(Runnable):
    """Return input unchanged, or apply optional transform (LCEL passthrough)."""
    def __init__(self, func: Optional[Callable[[Any], Any]] = None) -> None:
        self.func = func
        self.name = "Passthrough"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        return self.func(input) if self.func else input


class RunnableAssign(Runnable):
    """Assign mapped keys from input into a dict (LCEL assign pattern)."""
    def __init__(self, mapping: Dict[str, Runnable]) -> None:
        self.mapping = mapping
        self.name = "Assign"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        base = dict(input) if isinstance(input, dict) else {"input": input}
        base.update({k: r._process(input, config)
                     for k, r in self.mapping.items()})
        return base


class RunnableParallel(Runnable):
    """Run multiple runnables on the same input -> dict of results."""
    def __init__(self, steps: Dict[str, Runnable]) -> None:
        self.steps = steps
        self.name = "Parallel"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        return {k: r._process(input, config) for k, r in self.steps.items()}


class RunnableSequence(Runnable):
    """Chain runnables: output of step N feeds step N+1 (LCEL `|`)."""
    def __init__(self, steps: List[Runnable]) -> None:
        self.steps = steps
        self.name = "Sequence(" + " | ".join(s.name for s in steps) + ")"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        out = input
        for step in self.steps:
            out = step._process(out, config)
        return out

    def pipe(self, other: Runnable) -> "RunnableSequence":
        return RunnableSequence(list(self.steps) + [other])

    def stream(self, input: Any,
               config: Optional[Dict[str, Any]] = None) -> Iterator[Any]:
        # Stream through the last runnable so early steps stay batch.
        if len(self.steps) <= 1:
            yield from super().stream(input, config)
            return
        prefix = RunnableSequence(self.steps[:-1]).invoke(input, config)
        yield from self.steps[-1].stream(prefix, config)


# ─────────────────────────────────────────────────────────────────────────────
# output parsers
# ─────────────────────────────────────────────────────────────────────────────
class StrOutputParser(Runnable):
    def __init__(self) -> None:
        self.name = "StrOutputParser"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        return str(input)


class JsonOutputParser(Runnable):
    def __init__(self) -> None:
        self.name = "JsonOutputParser"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        text = str(input)
        m = re.search(r"[\[{].*[\]}]", text, re.S)
        return json.loads(m.group(0) if m else text)


class ListOutputParser(Runnable):
    def __init__(self, sep: str = ",") -> None:
        self.sep = sep
        self.name = "ListOutputParser"

    def invoke(self, input: Any, config: Optional[Dict[str, Any]] = None) -> Any:
        if isinstance(input, (list, tuple)):
            return list(input)
        return [x.strip() for x in str(input).split(self.sep) if x.strip()]


# ─────────────────────────────────────────────────────────────────────────────
# spec builder + reuse helpers
# ─────────────────────────────────────────────────────────────────────────────
def build_from_spec(spec: Any) -> Runnable:
    """Build a Runnable from a JSON pipeline spec (list of step dicts)."""
    if isinstance(spec, str):
        spec = json.loads(spec)
    if isinstance(spec, dict):
        spec = [spec] if "type" in spec else spec.get("steps", [])
    steps: List[Runnable] = []
    for item in spec or []:
        typ = str(item.get("type", "lambda")).casefold()
        if typ in ("lambda", "op"):
            op = str(item.get("op", "echo")).casefold()
            if op not in _OPS:
                raise ValueError("unknown op: " + op)
            steps.append(RunnableLambda(_OPS[op], "Lambda(" + op + ")"))
        elif typ in ("passthrough", "pass"):
            steps.append(RunnablePassthrough())
        elif typ == "parallel":
            steps.append(RunnableParallel({k: build_from_spec(v)
                                           for k, v in item.get("steps", {}).items()}))
        elif typ == "assign":
            steps.append(RunnableAssign({k: build_from_spec(v)
                                         for k, v in item.get("mapping", {}).items()}))
        elif typ in ("parser", "output_parser"):
            kind = str(item.get("kind", "str")).casefold()
            steps.append({"str": StrOutputParser, "json": JsonOutputParser,
                          "list": ListOutputParser}.get(kind, StrOutputParser)())
        elif typ == "sequence":
            steps.append(RunnableSequence(build_from_spec(item.get("steps", []))))
        else:
            raise ValueError("unknown step type: " + typ)
    return RunnableSequence(steps) if len(steps) != 1 else steps[0]


def from_chain(name: str) -> Runnable:
    """Wrap an EXISTING langchain_layer chain as a Runnable (reuse)."""
    def _call(input: Any) -> str:
        from brain import langchain_layer as lc
        kwargs = {"input": str(input)} if not isinstance(input, dict) else dict(input)
        return lc.chain_run(name, **kwargs)
    return RunnableLambda(_call, "Chain(" + name + ")")


def from_template(name: str) -> Runnable:
    """Wrap an EXISTING langchain_layer template as a Runnable (reuse)."""
    def _call(input: Any) -> str:
        from brain import langchain_layer as lc
        kwargs = {"input": str(input)} if not isinstance(input, dict) else dict(input)
        return lc.template_render(name, **kwargs)
    return RunnableLambda(_call, "Template(" + name + ")")


def register_pipeline(name: str, spec: Any) -> Dict[str, Any]:
    name = str(name or "").strip()
    if not name:
        return {"ok": False, "error": "name required"}
    try:
        pipeline = build_from_spec(spec)
    except Exception as exc:
        return {"ok": False, "error": f"invalid spec: {type(exc).__name__}: {exc}"}
    s = _load()
    s["pipelines"][name] = spec if isinstance(spec, (dict, list)) else json.loads(spec)
    _save(s)
    _audit("register_pipeline", {"name": name})
    return {"ok": True, "name": name, "description": pipeline.name}


def run_pipeline(name: str, input: str,
                 config: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    s = _load()
    if name not in s["pipelines"]:
        return {"ok": False, "error": "unknown pipeline"}
    pipeline = build_from_spec(s["pipelines"][name])
    try:
        result = pipeline._process(str(input), config or {"callbacks": CallbackManager(False)})
        return {"ok": True, "name": name, "pipeline": pipeline.name,
                "result": result}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def stats() -> Dict[str, Any]:
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "pipelines": len(_load()["pipelines"]), "ops": len(_OPS),
            "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return (f"🧠 LANGCHAIN LCEL {VERSION} [{LICENSE}]\n"
            f"   pipelines={g['pipelines']} ops={g['ops']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def tool_lcel(op: str = "check", text: str = "", payload: str = "",
              name: str = "", limit: int = 5) -> str:
    """Registry tool `lcel` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "ops":
            return json.dumps(sorted(_OPS), indent=2, ensure_ascii=False)
        if o == "pipelines":
            return json.dumps(_load()["pipelines"], indent=2, ensure_ascii=False)[:10000]
        if o == "register":
            r = register_pipeline(name, payload)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "run":
            r = run_pipeline(name, text)
            return ("✅ " + json.dumps(r, ensure_ascii=False, default=str)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "demo":
            p = RunnableSequence([RunnableLambda(_OPS["prefix"], "prefix"),
                                  RunnableLambda(_OPS["upper"], "upper"),
                                  StrOutputParser()])
            return "✅ " + str(p.invoke(text))
        if o == "stream":
            p = RunnableSequence([RunnableLambda(_OPS["upper"], "upper"),
                                  StrOutputParser()])
            return "✅ " + " | ".join(str(x) for x in list(p.stream(text))[:limit])
        if o == "audit":
            rows = audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(limit, 100)):]
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ lcel %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_lcel_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() != "lcel":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_lcel("stats")
    if sub == "ops":
        return tool_lcel("ops")
    if sub == "pipelines":
        return tool_lcel("pipelines")
    if sub == "register":
        return tool_lcel("register", name=rest, payload=extra)
    if sub == "run":
        return tool_lcel("run", name=rest, text=extra)
    if sub == "demo":
        return tool_lcel("demo", text=rest)
    if sub == "stream":
        return tool_lcel("stream", text=rest, limit=int(extra) if extra.isdigit() else 5)
    if sub == "audit":
        return tool_lcel("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
