"""CrewAI Layer v1.0 — brain/crewai_layer.py

Native house port (stdlib-only, offline, no API key, no ``crewai`` package) of
CrewAI (MIT): role-playing agent teams.

Ported surface
--------------
- ``Agent``     role / goal / backstory / llm / tools / delegation / memory
- ``Task``      description / expected_output / context / tools / output_file
                / output_json / guardrail (+ retries) / async_execution
- ``Crew``      sequential + hierarchical process, kickoff / kickoff_for_each,
                callbacks, usage metrics, persistence
- ``Flow``      @start / @listen / @router, persisted state, max-step guard
- Tools        BaseTool / @tool + calculator, file_read, directory_list, json_extract
- Memory       short-term, long-term (JSON) and entity memory, cosine retrieval
- Knowledge    TextKnowledgeSource / TextFileKnowledgeSource
- Output       TaskOutput / CrewOutput + output_file / output_json converters
- Audit        hash-chained via brain.super_guard.AuditLog

Commands (``crewai ...``): check | stats | agents | create_agent <name> <role>
| remove <name> | run <agents,csv> :: <task> ; <task> | tools | memory
| flow | demo | bench | audit | verify | reset
"""
from __future__ import annotations

import inspect
import json
import math
import os
import re
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/crewAIInc/crewAI"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "crewai_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "crewai_audit.jsonl"
_MEM_DIR = _DATA_DIR / "crewai_memory"

MAX_AGENTS = 64
MAX_TASKS = 200
MAX_ROWS = 25
MAX_ITER = 50
MAX_PROMPT_CHARS = 60_000
MAX_OUTPUT_CHARS = 20_000
MEMORY_MAX_ITEMS = 2_000
DELEGATE_PREFIX = "DELEGATE:"

_USAGE = ("crewai: check | stats | agents | create_agent <name> <role> | remove "
          "<name> | run <agents,csv> :: <task> ; <task> | tools | memory "
          "[add|search] | flow | demo | bench | audit | verify | reset")

_STOPWORDS = frozenset("""
a an and are as at be been being but by did do does for from had has have how i
if in into is it its of on or our so than that the their them then there these
they this to was were what when where which who will with you your
""".split())


# ---------------------------------------------------------------------------
# paths / state / audit
# ---------------------------------------------------------------------------

def state_path() -> Path:
    p = os.environ.get("OKTIMAS_CREWAI_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_CREWAI_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def memory_dir() -> Path:
    p = os.environ.get("OKTIMAS_CREWAI_MEMORY")
    return Path(p) if p else _MEM_DIR


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "agents": {}, "crews": {}, "flows": {},
            "stats": {"kicks": 0, "tasks": 0, "delegations": 0,
                      "guardrail_hits": 0, "tool_calls": 0, "llm_calls": 0,
                      "flows": 0}}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    for k in _blank()["stats"]:
        s["stats"].setdefault(k, 0)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, p)
    except Exception:
        pass


def _bump(key: str, n: int = 1) -> None:
    s = _load()
    s["stats"][key] = int(s["stats"].get(key, 0) or 0) + n
    _save(s)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="crewai", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _slug(name: str, default: str = "agent") -> str:
    v = re.sub(r"[^\w\-]+", "_", str(name or "").strip()).strip("_").lower()
    if not v or ".." in v:
        return default
    return v[:64]


def _now() -> float:
    return time.time()


def _iso(ts: Optional[float] = None) -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts if ts else _now()))


def _trunc(text: Any, limit: int = MAX_OUTPUT_CHARS) -> str:
    v = str(text if text is not None else "")
    return v if len(v) <= limit else v[:limit] + "…"


def _hash8(text: Any) -> str:
    import hashlib
    return hashlib.sha256(str(text if text is not None else "").encode("utf-8")).hexdigest()[:8]


def _interpolate(text: Any, inputs: Optional[Dict[str, Any]] = None) -> str:
    """CrewAI ``{placeholder}`` interpolation over kickoff inputs."""
    v = str(text if text is not None else "")
    if not inputs:
        return v
    def _sub(m):
        key = m.group(1)
        return str(inputs[key]) if key in inputs else m.group(0)
    return re.sub(r"\{([A-Za-z_][A-Za-z0-9_]*)\}", _sub, v)


def _invoke_llm(llm, prompt: str, agent=None, task=None) -> str:
    """Call an injectable llm_fn with 1..3 positional args, safely."""
    if not callable(llm):
        return ""
    try:
        sig = inspect.signature(llm)
        pos = [p for p in sig.parameters.values()
               if p.kind in (inspect.Parameter.POSITIONAL_ONLY,
                             inspect.Parameter.POSITIONAL_OR_KEYWORD)]
        varargs = any(p.kind == inspect.Parameter.VAR_POSITIONAL
                      for p in sig.parameters.values())
        if varargs or len(pos) >= 3:
            out = llm(prompt, agent, task)
        elif len(pos) == 2:
            out = llm(prompt, agent)
        else:
            out = llm(prompt)
    except (TypeError, ValueError):
        out = llm(prompt)
    _bump("llm_calls")
    return _trunc(out)


def _tokens(text: Any) -> List[str]:
    return [t for t in re.findall(r"[a-z0-9_]+", str(text or "").lower())
            if t not in _STOPWORDS and len(t) > 1]


def _cosine(a: Counter, b: Counter) -> float:
    if not a or not b:
        return 0.0
    common = set(a) & set(b)
    num = sum(a[t] * b[t] for t in common)
    da = math.sqrt(sum(v * v for v in a.values()))
    db = math.sqrt(sum(v * v for v in b.values()))
    return float(num) / (da * db) if da and db else 0.0


def _as_list(v: Any) -> List[Any]:
    if v is None:
        return []
    if isinstance(v, (list, tuple, set)):
        return list(v)
    return [v]


# ---------------------------------------------------------------------------
# MEMORY — short-term, long-term (JSON), entity memory
# ---------------------------------------------------------------------------

@dataclass
class MemoryItem:
    """Ek memory record with its cosine score."""
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    ts: float = 0.0
    score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {"text": self.text, "metadata": dict(self.metadata), "ts": self.ts}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "MemoryItem":
        return cls(text=str(d.get("text", "")), metadata=dict(d.get("metadata") or {}),
                   ts=float(d.get("ts", 0) or 0))


class VectorMemory:
    """Local vector store: bag-of-words + cosine, JSON persisted."""

    kind = "vector"

    def __init__(self, path: Optional[Path] = None, max_items: int = MEMORY_MAX_ITEMS):
        self.path = Path(path) if path else None
        self.max_items = int(max_items)
        self._items: List[MemoryItem] = []
        self._vectors: List[Counter] = []
        self._loaded = False
        if self.path is not None:
            self._load()

    def _load(self) -> None:
        if self._loaded or self.path is None:
            return
        self._loaded = True
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            rows = raw.get("items", []) if isinstance(raw, dict) else list(raw)
        except Exception:
            rows = []
        for d in rows:
            if not isinstance(d, dict):
                continue
            item = MemoryItem.from_dict(d)
            if item.text:
                self._items.append(item)
                self._vectors.append(Counter(_tokens(item.text)))

    def _flush(self) -> None:
        if self.path is None:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(self.path.suffix + ".tmp")
            tmp.write_text(json.dumps(
                {"kind": self.kind, "items": [i.to_dict() for i in self._items]},
                indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self.path)
        except Exception:
            pass

    def add(self, text: Any, metadata: Optional[Dict[str, Any]] = None) -> MemoryItem:
        body = _trunc(text, MAX_OUTPUT_CHARS).strip()
        if not body:
            return MemoryItem(text="")
        item = MemoryItem(text=body, metadata=dict(metadata or {}), ts=_now())
        self._items.append(item)
        self._vectors.append(Counter(_tokens(body)))
        if len(self._items) > self.max_items:
            drop = len(self._items) - self.max_items
            self._items = self._items[drop:]
            self._vectors = self._vectors[drop:]
        self._flush()
        return item

    def search(self, query: Any, k: int = 3) -> List[MemoryItem]:
        qv = Counter(_tokens(query))
        scored: List[MemoryItem] = []
        for item, vec in zip(self._items, self._vectors):
            score = _cosine(qv, vec)
            if score > 0:
                scored.append(MemoryItem(text=item.text, metadata=dict(item.metadata),
                                         ts=item.ts, score=round(score, 4)))
        scored.sort(key=lambda i: (-i.score, -i.ts))
        return scored[:max(1, int(k or 1))]

    def clear(self) -> int:
        n = len(self._items)
        self._items, self._vectors = [], []
        self._flush()
        return n

    def all(self, limit: int = 50) -> List[MemoryItem]:
        return list(self._items[-max(1, int(limit or 1)):])

    def __len__(self) -> int:
        return len(self._items)


class ShortTermMemory(VectorMemory):
    """In-process, ephemeral memory (CrewAI short-term memory)."""
    kind = "short_term"

    def __init__(self, max_items: int = 500):
        super().__init__(path=None, max_items=max_items)


class LongTermMemory(VectorMemory):
    """Persisted memory across runs (CrewAI long-term memory)."""
    kind = "long_term"

    def __init__(self, path: Optional[Path] = None, max_items: int = MEMORY_MAX_ITEMS):
        super().__init__(path=path or (memory_dir() / "long_term.json"),
                         max_items=max_items)


class EntityMemory:
    """Entity -> facts store extracted from capitalised phrases."""

    kind = "entity"

    def __init__(self, path: Optional[Path] = None, max_items: int = MEMORY_MAX_ITEMS):
        self.path = Path(path) if path else (memory_dir() / "entities.json")
        self.max_items = int(max_items)
        self._entities: Dict[str, List[Dict[str, Any]]] = {}
        self._load()
        self.vec = VectorMemory(path=None, max_items=max_items)

    def _load(self) -> None:
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                for name, rows in (raw.get("entities") or {}).items():
                    if isinstance(rows, list):
                        self._entities[str(name)] = [r for r in rows if isinstance(r, dict)]
        except Exception:
            pass

    def _flush(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(self.path.suffix + ".tmp")
            tmp.write_text(json.dumps({"kind": self.kind, "entities": self._entities},
                                      indent=2, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, self.path)
        except Exception:
            pass

    @staticmethod
    def extract(text: Any) -> List[str]:
        body = str(text or "")
        names = re.findall(r"\b([A-Z][a-zA-Z0-9]{2,}(?:\s+[A-Z][a-zA-Z0-9]{2,})?)\b", body)
        out: List[str] = []
        for name in names:
            if name.split()[0] in _STOPWORDS:
                continue
            if name not in out and len(out) < 12:
                out.append(name)
        return out

    def add(self, text: Any, metadata: Optional[Dict[str, Any]] = None) -> List[str]:
        body = str(text or "").strip()
        if not body:
            return []
        seen = self.extract(body)
        for name in seen:
            rows = self._entities.setdefault(name[:64], [])
            rows.append({"fact": _trunc(body, 600), "ts": _now(),
                         "metadata": dict(metadata or {})})
            if len(rows) > MAX_ROWS:
                del rows[:-MAX_ROWS]
        if seen:
            self._flush()
            self.vec.add(body, metadata={"entities": seen, **(metadata or {})})
        return seen

    def search(self, query: Any, k: int = 3) -> List[MemoryItem]:
        q = str(query or "")
        hits: List[MemoryItem] = []
        for name, rows in self._entities.items():
            if name.lower() in q.lower():
                for row in rows[-3:]:
                    hits.append(MemoryItem(text="%s: %s" % (name, row.get("fact", "")),
                                           metadata={"entity": name},
                                           ts=float(row.get("ts", 0) or 0), score=1.0))
        if len(hits) < int(k or 1):
            hits.extend(self.vec.search(q, k=int(k or 1)))
        return hits[:max(1, int(k or 1))]

    def clear(self) -> int:
        n = sum(len(v) for v in self._entities.values())
        self._entities = {}
        self.vec.clear()
        self._flush()
        return n

    def __len__(self) -> int:
        return sum(len(v) for v in self._entities.values())


SHORT_TERM = ShortTermMemory()
LONG_TERM: Optional[LongTermMemory] = None
ENTITY: Optional[EntityMemory] = None


def long_term() -> LongTermMemory:
    global LONG_TERM
    if LONG_TERM is None:
        LONG_TERM = LongTermMemory()
    return LONG_TERM


def entity_memory() -> EntityMemory:
    global ENTITY
    if ENTITY is None:
        ENTITY = EntityMemory()
    return ENTITY


def memory_stats() -> Dict[str, Any]:
    return {"short_term": len(SHORT_TERM), "long_term": len(long_term()),
            "entities": len(entity_memory()), "dir": str(memory_dir())}


def memory_reset() -> Dict[str, int]:
    return {"short_term": SHORT_TERM.clear(), "long_term": long_term().clear(),
            "entities": entity_memory().clear()}


# ---------------------------------------------------------------------------
# TOOLS
# ---------------------------------------------------------------------------

class BaseTool:
    """CrewAI ``BaseTool`` — a named, described, callable capability."""

    name = "tool"
    description = ""
    args: List[str] = []

    def __init__(self, name: Optional[str] = None, description: Optional[str] = None,
                 func: Optional[Callable] = None, args: Optional[Sequence[str]] = None):
        if name:
            self.name = str(name)
        if description is not None:
            self.description = str(description)
        if args is not None:
            self.args = list(args)
        self._func = func
        if self._func is None and not self.args:
            try:
                self.args = [p for p in inspect.signature(self._run).parameters
                             if p != "self"]
            except (TypeError, ValueError):
                self.args = []

    def _run(self, *args, **kwargs) -> str:
        if self._func is not None:
            return str(self._func(*args, **kwargs))
        return "❌ %s: no implementation" % self.name

    def run(self, *args, **kwargs) -> str:
        try:
            out = self._run(*args, **kwargs)
            _bump("tool_calls")
            return _trunc(out)
        except Exception as exc:
            return "❌ tool %s: %s: %s" % (self.name, type(exc).__name__,
                                          str(exc)[:160])

    def __call__(self, *args, **kwargs) -> str:
        return self.run(*args, **kwargs)

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "description": self.description,
                "args": list(self.args)}

    def __repr__(self) -> str:
        return "<Tool %s>" % self.name


CrewStructuredTool = BaseTool


def tool(name: str = "", description: str = ""):
    """``@tool`` decorator — wrap a function into a CrewAI-style tool."""
    def _wrap(fn: Callable) -> BaseTool:
        try:
            params = [p.name for p in inspect.signature(fn).parameters.values()
                      if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        except (TypeError, ValueError):
            params = []
        return BaseTool(name=name or fn.__name__,
                        description=(description or (fn.__doc__ or "").strip())[:500],
                        func=fn, args=params)
    return _wrap


_ALLOWED_BINOPS = {
    "Add": lambda a, b: a + b, "Sub": lambda a, b: a - b,
    "Mult": lambda a, b: a * b, "Div": lambda a, b: a / b,
    "FloorDiv": lambda a, b: a // b, "Mod": lambda a, b: a % b,
    "Pow": lambda a, b: a ** b,
}


def _safe_eval(expr: str) -> float:
    import ast as _ast
    node = _ast.parse(str(expr), mode="eval")

    def _ev(n):
        if isinstance(n, _ast.Expression):
            return _ev(n.body)
        if isinstance(n, _ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, _ast.UnaryOp) and isinstance(n.op, (_ast.UAdd, _ast.USub)):
            v = _ev(n.operand)
            return v if isinstance(n.op, _ast.UAdd) else -v
        if isinstance(n, _ast.BinOp):
            op = _ALLOWED_BINOPS.get(type(n.op).__name__)
            if op is None:
                raise ValueError("operator not allowed")
            left, right = _ev(n.left), _ev(n.right)
            if isinstance(n.op, _ast.Pow) and (abs(right) > 64 or abs(left) > 1e6):
                raise ValueError("power too large")
            out = op(left, right)
            if isinstance(out, int) and out.bit_length() > 4096:
                raise ValueError("result too large")
            return out
        raise ValueError("expression not allowed")
    return _ev(node)


class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Evaluate a pure arithmetic expression (+ - * / // % ** and parentheses)."
    args = ["expression"]

    def _run(self, expression: str = "") -> str:
        try:
            val = _safe_eval(expression)
        except Exception as exc:
            return "❌ calculator: %s" % str(exc)[:120]
        return ("%g" % val) if isinstance(val, float) else str(val)


class FileReadTool(BaseTool):
    name = "file_read"
    description = "Read a UTF-8 text file inside the project tree (path, optional limit)."
    args = ["path", "limit"]

    def _root(self) -> Path:
        return Path(__file__).resolve().parent.parent

    def _run(self, path: str = "", limit: int = 4000) -> str:
        p = Path(str(path or "")).expanduser()
        if not p.is_absolute():
            p = self._root() / p
        p = p.resolve()
        try:
            p.relative_to(self._root())
        except Exception:
            return "❌ file_read: path project tree se bahar hai"
        if not p.is_file():
            return "❌ file_read: file nahi mili"
        try:
            return _trunc(p.read_text(encoding="utf-8", errors="replace"),
                          int(limit or 4000))
        except Exception as exc:
            return "❌ file_read: %s" % str(exc)[:120]


class DirectoryListTool(BaseTool):
    name = "directory_list"
    description = "List entries of a directory inside the project tree."
    args = ["path"]

    def _run(self, path: str = ".") -> str:
        root = Path(__file__).resolve().parent.parent
        p = Path(str(path or ".")).expanduser()
        if not p.is_absolute():
            p = root / p
        p = p.resolve()
        try:
            p.relative_to(root)
        except Exception:
            return "❌ directory_list: path project tree se bahar hai"
        if not p.is_dir():
            return "❌ directory_list: directory nahi mili"
        rows = sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir())
        # Cap 200 se badha kar 5000: bade dirs (brain/ = 1400+ files) me sorted
        # order ke aakhri files bhi dikhni chahiye. 2026-12-02.
        # Note: BaseTool.run() output ko MAX_OUTPUT_CHARS (20k) par truncate
        # karta hai — is liye itne bade dirs par poori list kabhi nahi aati.
        return "\n".join(rows[:5000]) or "(empty)"


class JsonExtractTool(BaseTool):
    name = "json_extract"
    description = "Extract a dotted key path from a JSON string."
    args = ["payload", "key_path"]

    def _run(self, payload: str = "", key_path: str = "") -> str:
        try:
            data = json.loads(str(payload or "{}"))
        except Exception as exc:
            return "❌ json_extract: invalid JSON (%s)" % str(exc)[:80]
        cur = data
        for part in [p for p in str(key_path or "").split(".") if p]:
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            elif isinstance(cur, list) and part.lstrip("-").isdigit():
                idx = int(part)
                if not -len(cur) <= idx < len(cur):
                    return "❌ json_extract: index out of range"
                cur = cur[idx]
            else:
                return "❌ json_extract: key '%s' nahi mila" % part
        return json.dumps(cur, ensure_ascii=False)[:8000]


BUILTIN_TOOLS: Dict[str, BaseTool] = {
    t.name: t for t in (CalculatorTool(), FileReadTool(), DirectoryListTool(),
                        JsonExtractTool())
}


def list_tools() -> List[Dict[str, Any]]:
    return [t.to_dict() for t in BUILTIN_TOOLS.values()]


def get_tool(name: str) -> Optional[BaseTool]:
    return BUILTIN_TOOLS.get(_slug(name, ""))


# ---------------------------------------------------------------------------
# KNOWLEDGE — local text sources with cosine retrieval
# ---------------------------------------------------------------------------

class KnowledgeSource:
    """CrewAI ``BaseKnowledgeSource`` — queryable local text."""

    kind = "knowledge"

    def __init__(self, text: Any = "", name: str = "knowledge"):
        self.name = str(name or "knowledge")
        self._chunks: List[str] = []
        self._vectors: List[Counter] = []
        self.add_text(text)

    def add_text(self, text: Any) -> int:
        body = str(text or "").strip()
        if not body:
            return 0
        parts = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()] or [body]
        for part in parts:
            self._chunks.append(_trunc(part, 4000))
            self._vectors.append(Counter(_tokens(part)))
        return len(parts)

    def search(self, query: Any, k: int = 3) -> List[str]:
        qv = Counter(_tokens(query))
        scored = [(_cosine(qv, v), i) for i, v in enumerate(self._vectors)]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda x: -x[0])
        return [self._chunks[i] for _score, i in scored[:max(1, int(k or 1))]]

    def __len__(self) -> int:
        return len(self._chunks)


class TextKnowledgeSource(KnowledgeSource):
    """Knowledge from an inline string."""

    def __init__(self, text: Any = "", name: str = "text"):
        super().__init__(text, name)


class TextFileKnowledgeSource(KnowledgeSource):
    """Knowledge from a UTF-8 text file."""

    def __init__(self, path: str = "", name: str = ""):
        self.path_error = ""
        text = ""
        p = Path(str(path or ""))
        try:
            if not p.is_file():
                self.path_error = "file nahi mili"
            else:
                text = p.read_text(encoding="utf-8", errors="replace")
        except Exception as exc:
            self.path_error = "%s: %s" % (type(exc).__name__, str(exc)[:120])
        super().__init__(text, name or (p.name or "file"))


# ---------------------------------------------------------------------------
# AGENT
# ---------------------------------------------------------------------------

class Agent:
    """CrewAI ``Agent`` — role, goal, backstory, tools, delegation, memory."""

    def __init__(self, role: str = "", goal: str = "", backstory: str = "",
                 llm: Optional[Callable] = None, tools: Optional[Sequence[Any]] = None,
                 allow_delegation: bool = False, verbose: bool = False,
                 max_iter: int = MAX_ITER, memory: bool = True,
                 knowledge: Optional[Sequence[Any]] = None, name: str = "",
                 system_template: str = "", step_callback: Optional[Callable] = None,
                 cache: bool = True, **extra: Any):
        self.role = str(role or "Assistant").strip()[:120]
        self.goal = (str(goal or "").strip()
                     or "Deliver the best verified result for the assigned task.")
        self.backstory = (str(backstory or "").strip()
                          or "Experienced %s who verifies every claim." % self.role)
        self.llm = llm
        self.tools = list(tools or [])
        self.allow_delegation = bool(allow_delegation)
        self.verbose = bool(verbose)
        self.max_iter = max(1, min(int(max_iter or MAX_ITER), 500))
        self.memory = bool(memory)
        self.knowledge = list(knowledge or [])
        self.system_template = str(system_template or "")
        self.step_callback = step_callback
        self.cache = bool(cache)
        self.extra = dict(extra)
        self.name = str(name or self.role).strip()
        self.id = _slug(self.name, "agent")
        self.iterations = 0
        self.coworkers: List[Any] = []
        self.crew: Any = None
        self.last_tool_result = ""

    # -- tools -------------------------------------------------------
    def tool_map(self) -> Dict[str, BaseTool]:
        out: Dict[str, BaseTool] = {}
        for t in self.tools:
            if isinstance(t, BaseTool):
                out[t.name] = t
            elif isinstance(t, str):
                bt = BUILTIN_TOOLS.get(_slug(t, ""))
                if bt is not None:
                    out[bt.name] = bt
        return out

    def add_tool(self, t: Any) -> bool:
        if isinstance(t, str):
            t = BUILTIN_TOOLS.get(_slug(t, ""))
        if not isinstance(t, BaseTool):
            return False
        self.tools.append(t)
        return True

    def run_tool(self, name: str, args: Optional[Sequence[Any]] = None) -> str:
        t = self.tool_map().get(str(name or "").strip())
        if t is None:
            return "❌ tool '%s' is agent ke paas nahi" % name
        out = t.run(*_as_list(args))
        self.last_tool_result = out
        return out

    # -- memory / knowledge ------------------------------------------
    def recall(self, query: Any, k: int = 3) -> List[str]:
        k = max(1, int(k or 1))
        rows = [i.text for i in SHORT_TERM.search(query, k)]
        if self.memory:
            rows += [i.text for i in long_term().search(query, k)]
            rows += [i.text for i in entity_memory().search(query, k)]
        return rows[:k * 2]

    def knowledge_context(self, query: Any, k: int = 2) -> List[str]:
        out: List[str] = []
        for src in self.knowledge:
            try:
                out.extend(src.search(query, k))
            except Exception:
                continue
        return out[:4]

    def remember(self, text: Any, metadata: Optional[Dict[str, Any]] = None) -> None:
        if not self.memory:
            return
        body = str(text or "").strip()
        if not body:
            return
        meta = metadata or {"agent": self.name}
        SHORT_TERM.add(body, meta)
        long_term().add(body, meta)
        entity_memory().add(body, meta)

    # -- prompt ------------------------------------------------------
    def build_prompt(self, task: Any, description: str, context: str = "",
                     feedback: str = "") -> str:
        tools = self.tool_map()
        blocks = ["You are %s." % self.role,
                  "Your personal goal is: %s" % self.goal,
                  "Backstory: %s" % self.backstory, "",
                  "CURRENT TASK: %s" % _trunc(description, 4000)]
        expected = getattr(task, "expected_output", "") or ""
        if expected:
            blocks.append("Expected output: %s" % _trunc(expected, 1000))
        if context:
            blocks.append("Context from previous tasks:\n%s" % _trunc(context, 6000))
        recalled = self.recall(description, k=2)
        if recalled:
            blocks.append("Relevant memory:\n" +
                          "\n".join("- " + _trunc(r, 400) for r in recalled))
        kb = self.knowledge_context(description, k=2)
        if kb:
            blocks.append("Knowledge:\n" +
                          "\n".join("- " + _trunc(k, 600) for k in kb))
        if tools:
            blocks.append("Tools available (emit 'TOOL: name | arg' to call one):\n" +
                          "\n".join("- %s(%s): %s" % (t.name, ", ".join(t.args),
                                                      t.description)
                                    for t in tools.values()))
        if self.allow_delegation and self.coworkers:
            who = ", ".join("%s (%s)" % (a.role, a.name) for a in self.coworkers[:8])
            blocks.append("Coworkers: %s\nTo delegate emit: %s <coworker> :: <task>"
                          % (who, DELEGATE_PREFIX))
        if feedback:
            blocks.append("Previous attempt was rejected. Fix this: %s"
                          % _trunc(feedback, 1500))
        blocks.append("Answer with the deliverable only. Be concrete and verifiable.")
        text = "\n".join(blocks)
        if self.system_template:
            text = self.system_template.replace("{role}", self.role) + "\n\n" + text
        return _trunc(text, MAX_PROMPT_CHARS)

    # -- deterministic fallback (no llm injected) --------------------
    def _house_reply(self, task: Any, description: str, context: str = "",
                     feedback: str = "") -> str:
        expected = getattr(task, "expected_output", "") or "verified deliverable"
        steps = [s.strip() for s in re.split(r"[.;\n]", description) if s.strip()][:5]
        lines = ["[%s] %s" % (self.role, _trunc(description, 200))]
        for i, step in enumerate(steps, 1):
            lines.append("  %d. handled: %s" % (i, _trunc(step, 160)))
        lines.append("deliverable: %s" % _trunc(expected, 300))
        if context:
            lines.append("used context: %s" % _trunc(context.replace("\n", " "), 200))
        if self.last_tool_result:
            lines.append("last tool result: %s" % _trunc(self.last_tool_result, 200))
        if feedback:
            lines.append("revision applied: %s" % _trunc(feedback, 200))
        lines.append("engine: house (inject llm= for model output)")
        return "\n".join(lines)

    # -- execution ---------------------------------------------------
    def execute_task(self, task: Any, context: str = "", feedback: str = "") -> str:
        description = _interpolate(getattr(task, "description", ""),
                                   getattr(task, "inputs", None))
        prompt = self.build_prompt(task, description, context, feedback)
        raw = _invoke_llm(self.llm, prompt, self, task) if callable(self.llm) else ""
        if not str(raw or "").strip():
            raw = self._house_reply(task, description, context, feedback)
        raw = str(raw)
        if "TOOL:" in raw.upper():
            extra: List[str] = []
            for line in raw.splitlines():
                idx = line.upper().find("TOOL:")
                if idx < 0:
                    continue
                parts = [p.strip() for p in line[idx + 5:].split("|")]
                if not parts or not parts[0]:
                    continue
                extra.append("TOOL %s -> %s" % (parts[0], self.run_tool(parts[0],
                                                                       parts[1:])))
                if len(extra) >= 3:
                    break
            if extra:
                raw = raw + "\n" + "\n".join(extra)
        self.iterations += 1
        self.remember("%s: %s" % (self.role, _trunc(raw, 800)))
        if callable(self.step_callback):
            try:
                self.step_callback(self, raw)
            except Exception:
                pass
        return _trunc(raw)

    # -- serialization -----------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "id": self.id, "role": self.role,
                "goal": self.goal, "backstory": self.backstory,
                "tools": [t.name if isinstance(t, BaseTool) else str(t)
                          for t in self.tools],
                "allow_delegation": self.allow_delegation, "verbose": self.verbose,
                "max_iter": self.max_iter, "memory": self.memory,
                "has_llm": callable(self.llm)}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "Agent":
        return cls(role=d.get("role", ""), goal=d.get("goal", ""),
                   backstory=d.get("backstory", ""),
                   tools=list(d.get("tools") or []),
                   allow_delegation=bool(d.get("allow_delegation")),
                   verbose=bool(d.get("verbose")),
                   max_iter=int(d.get("max_iter") or MAX_ITER),
                   memory=bool(d.get("memory", True)), name=d.get("name", ""))

    def __repr__(self) -> str:
        return "<Agent %s role=%r tools=%d>" % (self.id, self.role, len(self.tools))


# ---------------------------------------------------------------------------
# TASK + OUTPUTS
# ---------------------------------------------------------------------------

@dataclass
class Task:
    """CrewAI ``Task`` — description, expected_output, context, tools, guardrails."""

    description: str = ""
    expected_output: str = ""
    agent: Any = None
    context: List[Any] = field(default_factory=list)
    tools: List[Any] = field(default_factory=list)
    async_execution: bool = False
    output_file: str = ""
    output_json: Any = None
    callback: Optional[Callable] = None
    guardrail: Optional[Callable] = None
    guardrail_max_retries: int = 3
    inputs: Optional[Dict[str, Any]] = None
    id: str = ""
    status: str = "pending"
    attempts: int = 0
    result: Optional["TaskOutput"] = None

    def __post_init__(self):
        self.description = str(self.description or "").strip()
        self.expected_output = str(self.expected_output or "").strip()
        self.context = _as_list(self.context)
        self.tools = _as_list(self.tools)
        self.id = self.id or "task-%s" % _hash8(self.description + self.expected_output)
        self.guardrail_max_retries = max(0, min(int(self.guardrail_max_retries or 0),
                                               10))

    @property
    def agent_role(self) -> str:
        return getattr(self.agent, "role", "") if self.agent is not None else ""

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "description": self.description,
                "expected_output": self.expected_output,
                "agent": getattr(self.agent, "name", "") if self.agent is not None else "",
                "agent_role": self.agent_role,
                "context": [getattr(c, "id", str(c)) for c in self.context],
                "async_execution": self.async_execution,
                "output_file": self.output_file, "status": self.status,
                "attempts": self.attempts,
                "tools": [getattr(t, "name", str(t)) for t in self.tools]}

    def __str__(self) -> str:
        return self.description[:120]


@dataclass
class TaskOutput:
    """What one task produced (CrewAI ``TaskOutput``)."""

    description: str = ""
    raw: str = ""
    agent: str = ""
    output_format: str = "raw"
    json_dict: Optional[Dict[str, Any]] = None
    attempts: int = 0
    guardrail_failures: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {"description": self.description, "raw": self.raw,
                "agent": self.agent, "output_format": self.output_format,
                "json_dict": self.json_dict, "attempts": self.attempts,
                "guardrail_failures": self.guardrail_failures}

    def __str__(self) -> str:
        return self.raw

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "TaskOutput":
        return cls(description=d.get("description", ""), raw=d.get("raw", ""),
                   agent=d.get("agent", ""),
                   output_format=d.get("output_format", "raw"),
                   json_dict=d.get("json_dict"),
                   attempts=int(d.get("attempts") or 0),
                   guardrail_failures=int(d.get("guardrail_failures") or 0))


@dataclass
class CrewOutput:
    """CrewAI ``CrewOutput`` — final raw text + every task output + usage."""

    raw: str = ""
    tasks_output: List[TaskOutput] = field(default_factory=list)
    token_usage: Dict[str, Any] = field(default_factory=dict)
    crew_name: str = ""
    process: str = "sequential"
    manager_summary: str = ""

    @property
    def json_dict(self) -> Dict[str, Any]:
        last = self.tasks_output[-1].json_dict if self.tasks_output else None
        if isinstance(last, dict):
            return last
        return {"raw": self.raw}

    @property
    def pydantic(self):
        """No pydantic dependency in this port — use ``json_dict``."""
        return None

    def to_dict(self) -> Dict[str, Any]:
        return {"raw": self.raw, "crew_name": self.crew_name,
                "process": self.process, "manager_summary": self.manager_summary,
                "token_usage": dict(self.token_usage),
                "tasks_output": [t.to_dict() for t in self.tasks_output]}

    def __str__(self) -> str:
        return self.raw


class CrewError(RuntimeError):
    """Raised for invalid crew definitions (no agents / no tasks)."""


# ---------------------------------------------------------------------------
# CREW
# ---------------------------------------------------------------------------

class Crew:
    """CrewAI ``Crew`` — agents + tasks + process (sequential / hierarchical)."""

    def __init__(self, agents: Optional[Sequence[Any]] = None,
                 tasks: Optional[Sequence[Any]] = None, process: str = "sequential",
                 verbose: bool = False, memory: bool = False,
                 manager_agent: Any = None, manager_llm: Optional[Callable] = None,
                 llm: Optional[Callable] = None, name: str = "",
                 task_callback: Optional[Callable] = None,
                 step_callback: Optional[Callable] = None,
                 before_kickoff_callbacks: Optional[Sequence[Callable]] = None,
                 after_kickoff_callbacks: Optional[Sequence[Callable]] = None,
                 max_rpm: Optional[int] = None, cache: bool = True, **extra: Any):
        self.agents = [a for a in _as_list(agents) if isinstance(a, Agent)]
        self.tasks = [t for t in _as_list(tasks) if isinstance(t, Task)]
        self.process = str(process or "sequential").strip().casefold()
        if self.process not in ("sequential", "hierarchical"):
            self.process = "sequential"
        self.verbose = bool(verbose)
        self.memory = bool(memory)
        self.manager_agent = manager_agent if isinstance(manager_agent, Agent) else None
        self.manager_llm = manager_llm
        self.llm = llm
        self.name = str(name or "crew").strip()[:80] or "crew"
        self.task_callback = task_callback
        self.step_callback = step_callback
        self.before_kickoff_callbacks = list(before_kickoff_callbacks or [])
        self.after_kickoff_callbacks = list(after_kickoff_callbacks or [])
        self.max_rpm = max_rpm
        self.cache = bool(cache)
        self.extra = dict(extra)
        self.delegations: List[Dict[str, Any]] = []
        self.last_output: Optional[CrewOutput] = None

    def add_agent(self, agent: Any) -> bool:
        if not isinstance(agent, Agent) or len(self.agents) >= MAX_AGENTS:
            return False
        self.agents.append(agent)
        return True

    def add_task(self, task: Any) -> bool:
        if not isinstance(task, Task) or len(self.tasks) >= MAX_TASKS:
            return False
        self.tasks.append(task)
        return True

    def kickoff(self, inputs: Optional[Dict[str, Any]] = None,
                input_files: Optional[Dict[str, Any]] = None) -> CrewOutput:
        data = dict(inputs or {})
        for cb in self.before_kickoff_callbacks:
            try:
                res = cb(dict(data))
                if isinstance(res, dict):
                    data = res
            except Exception:
                continue
        self._prepare(data)
        out = (self._run_hierarchical(data) if self.process == "hierarchical"
               else self._run_sequential(data))
        for cb in self.after_kickoff_callbacks:
            try:
                res = cb(out)
                if isinstance(res, CrewOutput):
                    out = res
            except Exception:
                continue
        self.last_output = out
        _bump("kicks")
        _audit("kickoff", {"crew": self.name, "process": self.process,
                           "tasks": len(self.tasks)}, _trunc(out.raw, 100))
        return out

    def kickoff_for_each(self, inputs: Sequence[Dict[str, Any]]) -> List[CrewOutput]:
        return [self.kickoff(dict(row or {})) for row in _as_list(inputs)]

    def usage_metrics(self) -> Dict[str, Any]:
        prompt_chars = sum(len(t.description) + len(t.expected_output)
                           for t in self.tasks)
        out_chars = sum(len(t.result.raw) for t in self.tasks if t.result is not None)
        return {"prompt_tokens": prompt_chars // 4,
                "completion_tokens": out_chars // 4,
                "total_tokens": (prompt_chars + out_chars) // 4,
                "tasks": len(self.tasks), "delegations": len(self.delegations),
                "successful_tasks": sum(1 for t in self.tasks if t.status == "done")}

    def _prepare(self, inputs: Dict[str, Any]) -> None:
        if not self.agents:
            raise CrewError("crew mein koi agent nahi")
        if not self.tasks:
            raise CrewError("crew mein koi task nahi")
        if len(self.agents) > MAX_AGENTS or len(self.tasks) > MAX_TASKS:
            raise CrewError("crew limits: %d agents / %d tasks"
                            % (MAX_AGENTS, MAX_TASKS))
        for i, task in enumerate(self.tasks):
            if not isinstance(task.agent, Agent):
                task.agent = self.agents[i % len(self.agents)]
            task.inputs = dict(inputs)
            task.status = "pending"
            task.attempts = 0
            task.result = None
        for agent in self.agents:
            agent.crew = self
            agent.coworkers = [a for a in self.agents if a is not agent]
            agent.iterations = 0
            agent.last_tool_result = ""
        self.delegations = []

    # -- sequential engine -------------------------------------------
    def _run_sequential(self, inputs: Dict[str, Any]) -> CrewOutput:
        results: Dict[str, TaskOutput] = {}
        pending = list(self.tasks)
        guard = 0
        while pending:
            guard += 1
            if guard > len(self.tasks) * 3 + 5:
                break
            ready = [t for t in pending
                     if all(getattr(c, "id", "") in results for c in t.context)]
            if not ready:
                break
            batch = [t for t in ready if t.async_execution]
            if len(batch) > 1:
                with ThreadPoolExecutor(max_workers=min(4, len(batch))) as pool:
                    outs = list(pool.map(
                        lambda t: self._execute_task(t, inputs, dict(results)), batch))
                for task, out in zip(batch, outs):
                    results[task.id] = out
                    pending.remove(task)
                continue
            task = ready[0]
            results[task.id] = self._execute_task(task, inputs, results)
            pending.remove(task)
        return self._build_output(results)

    def _build_output(self, results: Dict[str, TaskOutput]) -> CrewOutput:
        ordered = [results[t.id] for t in self.tasks if t.id in results]
        return CrewOutput(raw=(ordered[-1].raw if ordered else ""),
                          tasks_output=ordered, token_usage=self.usage_metrics(),
                          crew_name=self.name, process=self.process)

    def _execute_task(self, task: Task, inputs: Dict[str, Any],
                      results: Dict[str, TaskOutput]) -> TaskOutput:
        agent = task.agent if isinstance(task.agent, Agent) else self.agents[0]
        for extra_tool in task.tools:
            if isinstance(extra_tool, BaseTool) and extra_tool.name not in agent.tool_map():
                agent.tools.append(extra_tool)
        parts: List[str] = []
        for ctx_task in task.context:
            out = results.get(getattr(ctx_task, "id", ""))
            if out is not None:
                parts.append("[%s]\n%s" % (out.agent or "context",
                                           _trunc(out.raw, 4000)))
        if self.memory:
            for out in list(results.values())[-2:]:
                parts.append("[memory:%s]\n%s" % (out.agent or "agent",
                                                  _trunc(out.raw, 800)))
        context = "\n\n".join(parts)
        feedback = ""
        raw = ""
        attempts = 0
        result = TaskOutput(description=task.description, agent=agent.name)
        while attempts <= task.guardrail_max_retries:
            attempts += 1
            raw = agent.execute_task(task, context=context, feedback=feedback)
            raw = self._maybe_delegate(agent, task, raw, context)
            ok, fb = self._run_guardrail(task, raw, agent)
            if ok:
                break
            feedback = fb or "guardrail ne output reject kiya"
            result.guardrail_failures += 1
            _bump("guardrail_hits")
        task.attempts = attempts
        task.status = "done" if str(raw or "").strip() else "failed"
        result.raw = _trunc(raw)
        result.attempts = attempts
        result.output_format = "json" if task.output_json is not None else "raw"
        result.json_dict = self._as_json(task, result.raw)
        if task.output_file:
            self._write_output_file(task, result.raw)
        task.result = result
        for cb in (task.callback, self.task_callback):
            if callable(cb):
                try:
                    cb(result)
                except Exception:
                    pass
        _bump("tasks")
        return result

    # -- delegation ---------------------------------------------------
    def _maybe_delegate(self, agent: Agent, task: Task, raw: str,
                        context: str) -> str:
        text = str(raw or "").strip()
        if not text.upper().startswith(DELEGATE_PREFIX):
            return raw
        if not agent.allow_delegation:
            return text + "\n(delegation ignored: allow_delegation=False)"
        body = text.split(":", 1)[1] if ":" in text else ""
        target, _sep, sub = body.partition("::")
        want = _slug(target)
        match: Optional[Agent] = None
        for cand in agent.coworkers:
            if want in (_slug(cand.name), _slug(cand.role), cand.id):
                match = cand
                break
        if match is None:
            return text + "\n(delegation failed: coworker '%s' nahi mila)" % (
                target.strip()[:60])
        if not sub.strip():
            return text + "\n(delegation failed: sub-task khaali hai)"
        sub_task = Task(description=sub.strip(), expected_output=task.expected_output)
        delegated = match.execute_task(sub_task, context=context)
        self.delegations.append({"task": task.id, "from": agent.name,
                                 "to": match.name, "role": match.role, "ts": _iso()})
        _bump("delegations")
        return "delegated to %s (%s):\n%s" % (match.name, match.role, delegated)

    # -- guardrails ---------------------------------------------------
    def _run_guardrail(self, task: Task, raw: str, agent: Agent) -> Tuple[bool, str]:
        fn = task.guardrail
        if not callable(fn):
            return True, ""
        probe = TaskOutput(description=task.description, raw=raw, agent=agent.name)
        try:
            res = _invoke_guardrail(fn, probe, raw)
        except Exception as exc:
            return False, "guardrail error: %s: %s" % (type(exc).__name__,
                                                      str(exc)[:140])
        return _normalize_guardrail(res)

    # -- output converters --------------------------------------------
    def _as_json(self, task: Task, raw: str) -> Optional[Dict[str, Any]]:
        spec = task.output_json
        if spec is None:
            return None
        data: Any = None
        text = str(raw or "").strip()
        match = re.search(r"\{.*\}", text, re.S)
        if match:
            try:
                data = json.loads(match.group(0))
            except Exception:
                data = None
        if not isinstance(data, dict):
            data = {"result": text}
        if isinstance(spec, dict):
            return {str(k): data.get(k) for k in spec}
        if isinstance(spec, type) and getattr(spec, "__annotations__", None):
            return {k: data.get(k) for k in spec.__annotations__}
        return data

    def _write_output_file(self, task: Task, raw: str) -> bool:
        try:
            p = Path(str(task.output_file)).expanduser()
            if not p.is_absolute():
                p = Path.cwd() / p
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(str(raw or ""), encoding="utf-8")
            return True
        except Exception:
            return False

    # -- hierarchical engine -----------------------------------------
    def _run_hierarchical(self, inputs: Dict[str, Any]) -> CrewOutput:
        manager = self.manager_agent
        if manager is None:
            manager = Agent(
                role="Crew Manager",
                goal="Assign every task to the best specialist and verify the result.",
                backstory="Senior delivery manager who never ships an unverified task.",
                llm=self.manager_llm or self.llm, allow_delegation=True)
        manager.coworkers = list(self.agents)
        manager.crew = self
        plan = self._manager_plan(manager)
        results: Dict[str, TaskOutput] = {}
        for i, task in enumerate(self.tasks):
            chosen = plan.get(task.id) or (
                task.agent if isinstance(task.agent, Agent)
                else self.agents[i % len(self.agents)])
            task.agent = chosen
            self.delegations.append({"task": task.id, "from": manager.role,
                                     "to": chosen.name, "role": chosen.role,
                                     "ts": _iso()})
            results[task.id] = self._execute_task(task, inputs, results)
        out = self._build_output(results)
        summary = ""
        if callable(manager.llm):
            lines = ["You are the crew manager. Review these task outputs and give "
                     "a short final verdict (done / gaps / next action)."]
            for row in out.tasks_output:
                lines.append("- %s: %s" % (row.agent or "agent", _trunc(row.raw, 500)))
            summary = _invoke_llm(manager.llm, "\n".join(lines), manager, None)
        out.manager_summary = _trunc(summary, 4000)
        if out.manager_summary:
            out.raw = out.raw + "\n\nManager review:\n" + out.manager_summary
        _bump("delegations", len(self.delegations))
        return out

    def _manager_plan(self, manager: Agent) -> Dict[str, Agent]:
        if not callable(manager.llm) or not self.agents:
            return {}
        lines = ["Assign each task to one agent.", "Tasks:"]
        for i, task in enumerate(self.tasks, 1):
            lines.append("%d. %s" % (i, _trunc(task.description, 200)))
        lines.append("Agents:")
        for agent in self.agents:
            lines.append("- %s :: %s" % (agent.name, agent.role))
        lines.append("Reply only with lines: <task number> -> <agent name>")
        raw = _invoke_llm(manager.llm, "\n".join(lines), manager, None)
        plan: Dict[str, Agent] = {}
        for line in str(raw or "").splitlines():
            m = re.match(r"\s*(\d+)\s*(?:->|:|=)\s*([^,;|]+)", line)
            if not m:
                continue
            idx = int(m.group(1)) - 1
            if not 0 <= idx < len(self.tasks):
                continue
            want = m.group(2).strip()
            for agent in self.agents:
                if _slug(want) in (_slug(agent.name), _slug(agent.role), agent.id):
                    plan[self.tasks[idx].id] = agent
                    break
        return plan

    # -- serialization ------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "process": self.process,
                "verbose": self.verbose, "memory": self.memory,
                "agents": [a.to_dict() for a in self.agents],
                "tasks": [t.to_dict() for t in self.tasks],
                "delegations": list(self.delegations[-20:]),
                "usage": self.usage_metrics()}

    def __repr__(self) -> str:
        return "<Crew %r process=%s agents=%d tasks=%d>" % (
            self.name, self.process, len(self.agents), len(self.tasks))


def _invoke_guardrail(fn: Callable, probe: TaskOutput, raw: str):
    """Call a guardrail once, with TaskOutput (CrewAI style) or no args."""
    try:
        params = [p for p in inspect.signature(fn).parameters.values()
                  if p.kind in (inspect.Parameter.POSITIONAL_ONLY,
                                inspect.Parameter.POSITIONAL_OR_KEYWORD)]
    except (TypeError, ValueError):
        return fn(probe)
    return fn() if not params else fn(probe)


def _normalize_guardrail(res: Any) -> Tuple[bool, str]:
    """Normalise guardrail return: tuple(bool, feedback) | bool | str | None."""
    if res is None:
        return True, ""
    if isinstance(res, (tuple, list)):
        if not res:
            return True, ""
        ok = bool(res[0])
        fb = str(res[1]) if len(res) > 1 and res[1] is not None else ""
        return ok, fb
    if isinstance(res, bool):
        return res, ""
    if isinstance(res, str):
        text = res.strip()
        return (True, "") if not text else (False, text)
    return bool(res), ""


# ---------------------------------------------------------------------------
# FLOWS — @start / @listen / @router with persisted state
# ---------------------------------------------------------------------------

class FlowError(RuntimeError):
    """Raised when a flow has no @start method."""


class FlowState(dict):
    """Dict with attribute access — CrewAI ``Flow`` state object."""

    def __init__(self, data: Optional[Dict[str, Any]] = None, **kw: Any):
        super().__init__()
        base = dict(data or {})
        base.update(kw)
        for k, v in base.items():
            dict.__setitem__(self, k, v)

    def __getattr__(self, item: str) -> Any:
        try:
            return self[item]
        except KeyError:
            raise AttributeError(item)

    def __setattr__(self, key: str, value: Any) -> None:
        if key.startswith("_"):
            object.__setattr__(self, key, value)
            return
        self[key] = value

    def to_dict(self) -> Dict[str, Any]:
        return dict(self)

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FlowState":
        return cls(d or {})

    def save(self, path: Any) -> bool:
        try:
            p = Path(str(path))
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(dict(self), indent=2, ensure_ascii=False),
                         encoding="utf-8")
            return True
        except Exception:
            return False

    @classmethod
    def load(cls, path: Any) -> "FlowState":
        try:
            return cls(json.loads(Path(str(path)).read_text(encoding="utf-8")))
        except Exception:
            return cls()


def start(fn: Callable) -> Callable:
    """Mark a flow entry method."""
    fn._flow_kind = "start"
    fn._flow_triggers = ()
    return fn


def listen(*triggers: Any, or_: Optional[Sequence[str]] = None,
           and_: Optional[Sequence[str]] = None):
    """Mark a method to run after a trigger method (default OR)."""
    def _wrap(fn: Callable) -> Callable:
        trig: List[Any] = list(triggers)
        if or_:
            trig.extend(or_)
        if and_:
            trig.append(tuple(and_))
        fn._flow_kind = "listen"
        fn._flow_triggers = tuple(trig)
        return fn
    return _wrap


def router(fn: Callable) -> Callable:
    """Mark a method whose return value names the next method(s)."""
    fn._flow_kind = "router"
    fn._flow_triggers = getattr(fn, "_flow_triggers", ())
    return fn


def trigger_condition(*triggers: Any):
    """Attach triggers to a @router / @listen method."""
    def _wrap(fn: Callable) -> Callable:
        fn._flow_triggers = tuple(triggers)
        return fn
    return _wrap


def persist(fn: Callable) -> Callable:
    """Save flow state after this method."""
    fn._flow_persist = True
    return fn


class Flow:
    """CrewAI ``Flow`` — event-driven method orchestration with state."""

    def __init__(self, name: str = "", state: Optional[Dict[str, Any]] = None,
                 persistence: bool = False, path: Any = None, max_steps: int = 60):
        self.name = _slug(name or type(self).__name__, "flow")
        self.state = state if isinstance(state, FlowState) else FlowState(state or {})
        self.persistence = bool(persistence)
        self.path = (Path(str(path)) if path else
                     (memory_dir() / "flows" / (self.name + ".json")))
        self.max_steps = max(1, min(int(max_steps or 60), 500))
        self.executed: List[str] = []
        self.history: List[Dict[str, Any]] = []
        self.last_result: Any = None
        if self.persistence:
            self.state = FlowState.load(self.path) or self.state

    def _methods(self, kind: str) -> List[Tuple[str, Callable]]:
        out: List[Tuple[str, Callable]] = []
        for cls in reversed(type(self).__mro__):
            for attr_name, attr in cls.__dict__.items():
                if getattr(attr, "_flow_kind", "") == kind:
                    out.append((attr_name, getattr(self, attr_name)))
        return out

    def plot(self) -> Dict[str, Any]:
        nodes: List[Dict[str, str]] = []
        edges: List[Dict[str, str]] = []
        for kind in ("start", "listen", "router"):
            for name, fn in self._methods(kind):
                nodes.append({"id": name, "kind": kind})
                for trig in getattr(fn, "_flow_triggers", ()):
                    if isinstance(trig, str):
                        edges.append({"from": trig, "to": name})
                    elif isinstance(trig, tuple):
                        for sub in trig:
                            if isinstance(sub, str):
                                edges.append({"from": sub, "to": name,
                                              "mode": "and"})
        return {"name": self.name, "nodes": nodes, "edges": edges,
                "steps": len(self.executed)}

    def kickoff(self, inputs: Optional[Dict[str, Any]] = None) -> Any:
        for k, v in dict(inputs or {}).items():
            self.state[k] = v
        self.executed = []
        self.history = []
        results: List[Any] = []
        starts = self._methods("start")
        if not starts:
            raise FlowError("flow '%s' mein koi @start method nahi" % self.name)
        for name, fn in starts:
            results.append(self._run_method(name, fn))
        steps = 0
        while steps < self.max_steps:
            steps += 1
            ran = False
            for name, fn in self._methods("listen"):
                if name in self.executed:
                    continue
                if not self._trigger_ok(getattr(fn, "_flow_triggers", ())):
                    continue
                results.append(self._run_method(name, fn))
                ran = True
                break
            if not ran:
                for name, fn in self._methods("router"):
                    if name in self.executed:
                        continue
                    if not self._trigger_ok(getattr(fn, "_flow_triggers", ())):
                        continue
                    choice = self._run_method(name, fn)
                    results.append(choice)
                    ran = True
                    for target in _as_list(choice):
                        tname = str(target or "").strip()
                        tfn = getattr(self, tname, None) if tname else None
                        if callable(tfn) and tname not in self.executed:
                            results.append(self._run_method(tname, tfn))
                    break
            if not ran:
                break
        self.last_result = results[-1] if results else None
        if self.persistence:
            self.state.save(self.path)
        _bump("flows")
        _audit("flow", {"flow": self.name, "steps": len(self.executed)},
               ",".join(self.executed[-6:]))
        return self.last_result

    def _run_method(self, name: str, fn: Callable) -> Any:
        self.executed.append(name)
        try:
            out = fn()
        except Exception as exc:
            self.history.append({"method": name, "ok": False, "ts": _iso(),
                                 "error": "%s: %s" % (type(exc).__name__,
                                                      str(exc)[:160])})
            raise
        self.history.append({"method": name, "ok": True, "ts": _iso()})
        if getattr(fn, "_flow_persist", False) or self.persistence:
            self.state.save(self.path)
        return out

    def _trigger_ok(self, triggers: Sequence[Any]) -> bool:
        trig = list(triggers or [])
        if not trig:
            return True
        ands = [t for t in trig if isinstance(t, tuple)]
        plain = [t for t in trig if not isinstance(t, tuple)]
        for group in ands:
            if not all(str(g) in self.executed for g in group):
                return False
        if plain:
            hit = False
            for t in plain:
                if callable(t):
                    try:
                        if bool(t(self.state)):
                            hit = True
                    except Exception:
                        continue
                elif str(t) in self.executed:
                    hit = True
            if not hit:
                return False
        return True

    def __repr__(self) -> str:
        return "<Flow %r steps=%d>" % (self.name, len(self.executed))


# ---------------------------------------------------------------------------
# SAMPLE FLOW (used by demo / tool / docs)
# ---------------------------------------------------------------------------

class ResearchFlow(Flow):
    """plan -> research -> route -> report | revise."""

    def __init__(self, name: str = "research_flow", **kw: Any):
        super().__init__(name, **kw)

    @start
    def plan(self) -> List[str]:
        topic = str(self.state.get("topic") or "OKTIMAS")
        self.state.topic = topic
        self.state.plan = ["collect", "verify", "report"]
        return self.state.plan

    @listen("plan")
    def research(self) -> List[str]:
        topic = str(self.state.get("topic") or "OKTIMAS")
        self.state.facts = ["%s: scope defined" % topic,
                            "%s: offline stdlib port" % topic,
                            "%s: audited run" % topic]
        return self.state.facts

    @router
    @trigger_condition("research")
    def choose(self) -> str:
        return "report" if len(self.state.get("facts") or []) >= 2 else "revise"

    def report(self) -> str:
        facts = self.state.get("facts") or []
        self.state.report = "%s -> %d facts verified" % (self.state.get("topic"),
                                                         len(facts))
        return self.state.report

    def revise(self) -> str:
        self.state.report = "insufficient facts"
        return self.state.report


# ---------------------------------------------------------------------------
# REGISTRY — agents persisted in state, llm kept in memory
# ---------------------------------------------------------------------------

_LIVE_LLMS: Dict[str, Callable] = {}


def create_agent(name: str = "", role: str = "", goal: str = "",
                 backstory: str = "", llm_fn: Optional[Callable] = None,
                 tools: Optional[Sequence[Any]] = None,
                 allow_delegation: bool = False, memory: bool = True,
                 verbose: bool = False, max_iter: int = MAX_ITER) -> Agent:
    s = _load()
    nm = str(name or role or "assistant").strip()[:60] or "assistant"
    aid = _slug(nm)
    if aid not in s["agents"] and len(s["agents"]) >= MAX_AGENTS:
        raise CrewError("max agents %d reached" % MAX_AGENTS)
    agent = Agent(role=role or nm, goal=goal, backstory=backstory, llm=llm_fn,
                  tools=list(tools or []), allow_delegation=allow_delegation,
                  memory=memory, verbose=verbose, max_iter=max_iter, name=nm)
    if callable(llm_fn):
        _LIVE_LLMS[agent.id] = llm_fn
    s["agents"][agent.id] = agent.to_dict()
    _save(s)
    return agent


def get_agent(name: str) -> Optional[Agent]:
    s = _load()
    aid = _slug(name, "")
    d = s["agents"].get(aid)
    if not isinstance(d, dict):
        return None
    agent = Agent.from_dict(d)
    if aid in _LIVE_LLMS:
        agent.llm = _LIVE_LLMS[aid]
    return agent


def list_agents() -> List[Dict[str, Any]]:
    s = _load()
    return [dict(d, id=k) for k, d in sorted(s["agents"].items())]


def remove_agent(name: str) -> bool:
    s = _load()
    aid = _slug(name, "")
    if aid not in s["agents"]:
        return False
    del s["agents"][aid]
    _LIVE_LLMS.pop(aid, None)
    _save(s)
    return True


def task_from_spec(spec: Any, agent: Optional[Agent] = None) -> Task:
    if isinstance(spec, Task):
        spec.agent = spec.agent if isinstance(spec.agent, Agent) else agent
        return spec
    if isinstance(spec, dict):
        return Task(description=spec.get("description", spec.get("task", "")),
                    expected_output=spec.get("expected_output", ""),
                    agent=spec.get("agent") or agent,
                    output_file=spec.get("output_file", ""),
                    output_json=spec.get("output_json"),
                    async_execution=bool(spec.get("async_execution")),
                    guardrail_max_retries=int(spec.get("guardrail_max_retries", 3)))
    return Task(description=str(spec or ""), agent=agent)


def build_crew(agents: Sequence[Any], tasks: Sequence[Any],
               process: str = "sequential", llm_fn: Optional[Callable] = None,
               name: str = "", memory: bool = False,
               manager_llm: Optional[Callable] = None) -> Crew:
    resolved: List[Agent] = []
    for row in _as_list(agents):
        if isinstance(row, Agent):
            resolved.append(row)
            continue
        found = get_agent(str(row))
        if found is None:
            found = create_agent(str(row), role=str(row), llm_fn=llm_fn)
        elif callable(llm_fn) and not callable(found.llm):
            found.llm = llm_fn
        resolved.append(found)
    task_objs = [task_from_spec(t, resolved[i % len(resolved)] if resolved else None)
                 for i, t in enumerate(_as_list(tasks))]
    return Crew(agents=resolved, tasks=task_objs, process=process, name=name,
                memory=memory, llm=llm_fn, manager_llm=manager_llm)


def run_crew(agents: Sequence[Any], tasks: Sequence[Any],
             process: str = "sequential", inputs: Optional[Dict[str, Any]] = None,
             llm_fn: Optional[Callable] = None, name: str = "",
             memory: bool = False) -> CrewOutput:
    crew = build_crew(agents, tasks, process=process, llm_fn=llm_fn, name=name,
                      memory=memory)
    return crew.kickoff(inputs)


def stats() -> Dict[str, Any]:
    s = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "agents": len(s["agents"]), "crews": len(s["crews"]),
            "flows": len(s["flows"]), "live_llms": len(_LIVE_LLMS),
            "tools": sorted(BUILTIN_TOOLS), "memory": memory_stats(),
            "stats": s["stats"], "state": str(state_path())}


def check_view() -> str:
    g = stats()
    st = g["stats"]
    return ("🤖 CREWAI LAYER %s [%s]\n" % (VERSION, LICENSE) +
            "   agents=%d crews=%d flows=%d tools=%d\n" % (
                g["agents"], g["crews"], g["flows"], len(g["tools"])) +
            "   kicks=%s tasks=%s delegations=%s guardrails=%s\n" % (
                st.get("kicks", 0), st.get("tasks", 0),
                st.get("delegations", 0), st.get("guardrail_hits", 0)) +
            "   memory: short=%d long=%d entities=%d\n" % (
                g["memory"]["short_term"], g["memory"]["long_term"],
                g["memory"]["entities"]) +
            "   state=%s\n   %s" % (g["state"], _USAGE))


def audit_tail(n: int = 20) -> List[str]:
    try:
        rows = audit_path().read_text(encoding="utf-8").splitlines()
        return rows[-max(1, min(int(n or 20), 100)):]
    except Exception:
        return []


def verify_audit() -> Dict[str, Any]:
    path = audit_path()
    if not path.exists():
        return {"ok": True, "entries": 0, "broken": []}
    lines = path.read_text(encoding="utf-8").splitlines()
    prev = ""
    broken: List[int] = []
    for i, line in enumerate(lines):
        try:
            obj = json.loads(line)
        except Exception:
            broken.append(i)
            continue
        if obj.get("prev", "") != prev:
            broken.append(i)
        prev = obj.get("hash", prev)
    return {"ok": not broken, "entries": len(lines), "broken": broken}


def reset() -> str:
    try:
        state_path().unlink(missing_ok=True)
    except Exception:
        pass
    _LIVE_LLMS.clear()
    _audit("reset", {})
    return "reset ok"


# ---------------------------------------------------------------------------
# DEMO / BENCH
# ---------------------------------------------------------------------------

def demo() -> Dict[str, Any]:
    checks: Dict[str, Any] = {}
    try:
        researcher = Agent(role="Researcher", goal="Collect verified facts",
                           backstory="Fact-first analyst", memory=False)
        writer = Agent(role="Writer", goal="Turn facts into a short brief",
                       backstory="Terse technical writer", memory=False)
        t1 = Task(description="List 3 verified facts about {project}",
                  expected_output="3 bullet facts", agent=researcher)
        t2 = Task(description="Write a 2-line brief from the facts",
                  expected_output="2 lines", agent=writer, context=[t1])
        out = Crew(agents=[researcher, writer], tasks=[t1, t2],
                   name="demo-crew").kickoff({"project": "OKTIMAS"})
        checks["crew_sequential"] = bool(out.raw) and len(out.tasks_output) == 2
        checks["context_propagated"] = "used context" in out.tasks_output[1].raw
    except Exception as exc:
        checks["crew_sequential"] = False
        checks["crew_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])

    try:
        a = Agent(role="Analyst", memory=False)
        b = Agent(role="Editor", memory=False)
        tasks = [Task(description="draft the note", agent=a),
                 Task(description="polish the note", agent=b)]

        def mgr(prompt, agent=None, task=None):
            return ("1 -> analyst\n2 -> editor" if "Assign each task" in prompt
                    else "verdict: done")

        hout = Crew(agents=[a, b], tasks=tasks, process="hierarchical",
                    name="demo-hier", manager_llm=mgr).kickoff()
        checks["crew_hierarchical"] = (hout.process == "hierarchical"
                                       and bool(hout.manager_summary))
        checks["hierarchical_tasks"] = len(hout.tasks_output) == 2
    except Exception as exc:
        checks["crew_hierarchical"] = False
        checks["hier_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])

    try:
        calls = {"n": 0}

        def strict(probe):
            calls["n"] += 1
            return (len(str(probe.raw)) > 4000, "output too short")

        gt = Task(description="produce a long deliverable",
                  agent=Agent(role="Writer", memory=False),
                  guardrail=strict, guardrail_max_retries=2)
        gout = Crew(agents=[gt.agent], tasks=[gt]).kickoff()
        checks["guardrail_retry"] = gout.tasks_output[0].guardrail_failures == 3
        checks["guardrail_attempts"] = calls["n"] == 3
    except Exception as exc:
        checks["guardrail_retry"] = False
        checks["guardrail_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])

    try:
        flow = ResearchFlow()
        res = flow.kickoff({"topic": "CrewAI"})
        checks["flow_route"] = str(res) == "CrewAI -> 3 facts verified"
        checks["flow_steps"] = flow.executed == ["plan", "research", "choose",
                                                 "report"]
    except Exception as exc:
        checks["flow_route"] = False
        checks["flow_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])

    try:
        calc = BaseTool(name="add", func=lambda x, y: _safe_eval("%s+%s" % (x, y)))
        checks["tool_call"] = calc.run(2, 3) == "5"
        SHORT_TERM.add("demo memory alpha beta")
        checks["memory_roundtrip"] = bool(SHORT_TERM.search("alpha beta"))
    except Exception as exc:
        checks["tool_call"] = False
        checks["tool_error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])

    ok = all(bool(v) for k, v in checks.items() if not k.endswith("error"))
    return {"ok": ok, "checks": checks, "version": VERSION}


def bench(n: int = 20, dim: int = 0) -> Dict[str, Any]:
    n = max(1, min(int(n or 1), 500))
    a = Agent(role="Planner", memory=False)
    b = Agent(role="Executor", memory=False)
    tasks = [Task(description="plan a 3-step move for {goal}", agent=a),
             Task(description="execute the plan for {goal}", agent=b)]
    crew = Crew(agents=[a, b], tasks=tasks, name="bench-crew")
    t0 = time.perf_counter()
    for i in range(n):
        crew.kickoff({"goal": "run-%d" % i})
    elapsed = time.perf_counter() - t0
    return {"runs": n, "tasks": n * len(tasks),
            "ms_total": round(elapsed * 1000, 2),
            "ms_per_run": round(elapsed * 1000 / n, 2),
            "tasks_per_sec": round((n * len(tasks)) / elapsed, 1) if elapsed else 0.0,
            "process": "sequential", "llm": "house"}


# ---------------------------------------------------------------------------
# TOOL + COMMAND ROUTER
# ---------------------------------------------------------------------------

def tool_crewai(op: str = "check", agents: str = "", tasks: str = "",
                process: str = "sequential", name: str = "", role: str = "",
                text: str = "", query: str = "", k: int = 3, limit: int = 20,
                inputs: str = "", memory: bool = False) -> str:
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status", "help"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "agents":
            return json.dumps(list_agents(), indent=2, ensure_ascii=False)
        if o in ("create_agent", "create"):
            nm = (name or text or role or "assistant").strip()
            ag = create_agent(nm, role=role or nm, goal=query)
            return "✅ created agent %s (role=%s)" % (ag.name, ag.role)
        if o in ("remove_agent", "remove"):
            return ("✅ removed" if remove_agent(name or text)
                    else "❌ agent nahi mila")
        if o == "tools":
            return json.dumps(list_tools(), indent=2, ensure_ascii=False)
        if o in ("crew", "run", "kickoff"):
            names = [x.strip() for x in re.split(r"[,|]", agents) if x.strip()]
            if not names:
                names = ["assistant"]
            specs = [x.strip() for x in re.split(r";", tasks or text) if x.strip()]
            if not specs:
                specs = [text or "Deliver a short, verified report."]
            data: Dict[str, Any] = {}
            payload = str(inputs or "").strip()
            if payload:
                if payload.startswith("{"):
                    try:
                        parsed = json.loads(payload)
                        data = parsed if isinstance(parsed, dict) else {"input": parsed}
                    except Exception:
                        data = {"input": payload}
                else:
                    data = {"input": payload}
            out = run_crew(names, specs, process=process, inputs=data,
                           name=name or "tool-crew", memory=bool(memory))
            return json.dumps(out.to_dict(), indent=2, ensure_ascii=False)[:12000]
        if o in ("memory_add", "remember"):
            body = text or query or "note"
            entity_memory().add(body)
            long_term().add(body, {"source": "tool"})
            return "✅ memory saved (%d items)" % len(long_term())
        if o in ("memory_search", "recall"):
            q = text or query or ""
            rows = [i.text for i in long_term().search(q, int(k or 3))]
            rows += [i.text for i in entity_memory().search(q, int(k or 3))]
            return ("\n".join("• " + _trunc(r, 400) for r in rows)
                    or "🤖 memory: kuch nahi mila")
        if o == "flow":
            flow = ResearchFlow()
            res = flow.kickoff({"topic": text or query or "OKTIMAS"})
            return json.dumps({"result": res, "executed": flow.executed,
                               "state": flow.state.to_dict(),
                               "plot": flow.plot()},
                              indent=2, ensure_ascii=False)[:12000]
        if o == "demo":
            d = demo()
            return (("✅ " + json.dumps(d, ensure_ascii=False)) if d.get("ok")
                    else ("❌ " + json.dumps(d.get("checks"), ensure_ascii=False)))
        if o == "bench":
            return "✅ " + json.dumps(bench(int(limit or 20)), ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(int(limit or 20))
            return "\n".join(rows) if rows else "🤖 audit: khaali"
        if o == "verify":
            return json.dumps(verify_audit(), indent=2, ensure_ascii=False)
        if o == "reset":
            return reset()
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ crewai %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_crewai_command(text, raw: str = ""):
    t = str(text or "").strip()
    head = t.split(maxsplit=1)
    if not head or head[0].casefold() not in ("crewai", "crewai_layer"):
        return None
    body = head[1].strip() if len(head) > 1 else ""
    sub, _sep, args = body.partition(" ")
    sub = sub.casefold()
    args = args.strip()
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_crewai("stats")
    if sub == "agents":
        return tool_crewai("agents")
    if sub == "tools":
        return tool_crewai("tools")
    if sub in ("create_agent", "create"):
        nm, _s, role = args.partition(" ")
        return tool_crewai("create_agent", name=nm, role=role or nm)
    if sub in ("remove", "remove_agent"):
        return tool_crewai("remove", name=args)
    if sub in ("run", "crew", "kickoff"):
        agents_part, sep, tasks_part = args.partition("::")
        if not sep:
            agents_part, tasks_part = args, ""
        return tool_crewai("run", agents=agents_part, tasks=tasks_part)
    if sub == "memory":
        kind, _s, val = args.partition(" ")
        if kind.casefold() in ("add", "remember"):
            return tool_crewai("memory_add", text=val)
        if kind.casefold() in ("search", "recall", "find"):
            return tool_crewai("memory_search", query=val)
        return "❌ crewai memory: add <text> | search <query>"
    if sub == "flow":
        return tool_crewai("flow", text=args)
    if sub == "demo":
        return tool_crewai("demo")
    if sub in ("bench", "audit"):
        return tool_crewai(sub, limit=int(args) if args.isdigit() else 20)
    if sub == "verify":
        return tool_crewai("verify")
    if sub == "reset":
        return tool_crewai("reset")
    return "❌ " + _USAGE


def crewai_get_info() -> Dict[str, Any]:
    return {"name": "CrewAI", "version": VERSION, "license": LICENSE,
            "source": SOURCE, "agents": list_agents(),
            "tools": sorted(BUILTIN_TOOLS), "memory": memory_stats(),
            "features": ["agent", "task", "crew_sequential", "crew_hierarchical",
                         "delegation", "guardrails", "tools", "memory",
                         "knowledge", "flows", "routers", "output_converters",
                         "callbacks", "async_tasks", "audit"],
            "module": "brain.crewai_layer"}
