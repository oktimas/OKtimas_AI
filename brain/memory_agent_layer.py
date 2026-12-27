"""LangChain Memory Agent Layer v1.0 — brain/memory_agent_layer.py

Feature adopted: langchain-ai/memory-agent (**MIT**, LICENSE verbatim +
ORIGIN.md in `external/memory_agent/`). Upstream = a LangGraph ReAct agent
whose `upsert_memory(content, context, memory_id?)` tool saves user-scoped
memories into a Store; `call_model` injects retrieved memories into the
system prompt; `route_message` sends tool calls to `store_memory`.

Native house port (stdlib-only, offline, no API key): Context / State /
upsert_memory (create, dedupe-update, correction-update) / scoped retrieval /
ReAct graph nodes + loop / <memories> prompt block / redacted audit.

Commands (`memoryagent ...`): check | stats | users | list [user_id] |
get <id> | save <content> [--user UID] [--context CTX] [--id ID] |
search <query> [user_id] [limit] | context <query> [user_id] |
chat <message> [user_id] | graph | forget <id> confirm=yes | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/langchain-ai/memory-agent"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "memory_agent_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "memory_agent_audit.jsonl"

MAX_TEXT = 50_000
MAX_MEMORIES = 5_000
MAX_TURNS = 8
END = "__end__"

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful assistant with persistent memory.\n"
    "<memories>{user_info}</memories>\n"
    "Current time: {time}\n"
    "Use the upsert_memory tool when the user tells you something worth "
    "remembering. If a memory conflicts with an existing one, UPDATE it "
    "with memory_id instead of creating a duplicate."
)

_USAGE = ("memoryagent: check | stats | users | list [user_id] | get <id> | "
          "save <content> [--user UID] [--context CTX] [--id ID] | "
          "search <query> [user_id] [limit] | context <query> [user_id] | "
          "chat <message> [user_id] | graph | forget <id> confirm=yes | audit")

_SAVE_CUES = [
    re.compile(r"\bremember\s+(?:that\s+)?(?:i\s+)?(.+)", re.I),
    re.compile(r"\bmy\s+name\s+is\s+(.+)", re.I),
    re.compile(r"\bi\s+(?:prefer|like|need|want|use)\s+(.+)", re.I),
    re.compile(r"\balways\s+(.+)", re.I),
    re.compile(r"\bnever\s+(.+)", re.I),
]


@dataclass(kw_only=True)
class Context:
    """Upstream `Context`: user_id + model + system_prompt, env fallback."""
    user_id: str = "default"
    model: str = "oktimas://local"
    system_prompt: str = DEFAULT_SYSTEM_PROMPT

    def __post_init__(self) -> None:
        if self.user_id == "default":
            self.user_id = os.environ.get("USER_ID", "default")
        if self.model == "oktimas://local":
            self.model = os.environ.get("MODEL", self.model)
        if self.system_prompt == DEFAULT_SYSTEM_PROMPT:
            self.system_prompt = os.environ.get("SYSTEM_PROMPT", self.system_prompt)


@dataclass
class State:
    """Upstream `State`: append-only message list."""
    messages: List[Dict[str, Any]] = field(default_factory=list)


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMORY_AGENT_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMORY_AGENT_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_seq": 1, "memories": {}}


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
            tool="memory_agent", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _user(uid: str) -> str:
    v = re.sub(r"[^\w\-]+", "_", str(uid or "default").strip().casefold()).strip("_")
    return v[:64] or "default"


def _namespace(user_id: str) -> str:
    """Upstream key ("memories", user_id) -> local "memories/<user>"."""
    return "memories/" + _user(user_id)


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _jaccard(a: List[str], b: List[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def upsert_memory(content: str, context: str = "", user_id: str = "default",
                  memory_id: str = "", source: str = "agent_tool") -> Dict[str, Any]:
    """Store or UPDATE a memory. Corrections never create duplicates."""
    content = str(content or "").strip()
    if len(content) < 3:
        return {"ok": False, "error": "content too short"}
    if len(content) > MAX_TEXT:
        return {"ok": False, "error": "content too large"}
    s = _load()
    ns = _namespace(user_id)
    toks = _tokens(content)
    if memory_id and memory_id in s["memories"]:
        m = s["memories"][memory_id]
        if m.get("namespace") != ns:
            return {"ok": False, "error": "memory belongs to another user"}
        m["content"] = content
        m["context"] = str(context or "")[:2000]
        m["tokens"] = toks
        m["updated"] = time.time()
        m["source"] = source
        _save(s)
        _audit("upsert_memory", {"id": memory_id, "op": "update", "ns": ns})
        return {"ok": True, "id": memory_id, "op": "update", "namespace": ns}
    if len(s["memories"]) >= MAX_MEMORIES:
        return {"ok": False, "error": "memory cap reached"}
    for mid, m in s["memories"].items():
        if m.get("namespace") == ns and _jaccard(toks, m.get("tokens", [])) >= 0.8:
            m["content"] = content
            m["context"] = str(context or "")[:2000]
            m["tokens"] = toks
            m["updated"] = time.time()
            m["uses"] = int(m.get("uses", 0)) + 1
            _save(s)
            _audit("upsert_memory", {"id": mid, "op": "dedupe-update", "ns": ns})
            return {"ok": True, "id": mid, "op": "dedupe-update", "namespace": ns}
    mid = uuid.uuid4().hex
    s["memories"][mid] = {
        "id": mid, "namespace": ns, "user_id": _user(user_id),
        "content": content, "context": str(context or "")[:2000],
        "tokens": toks, "uses": 0, "source": source,
        "created": time.time(), "updated": time.time(),
    }
    _save(s)
    _audit("upsert_memory", {"id": mid, "op": "create", "ns": ns})
    return {"ok": True, "id": mid, "op": "create", "namespace": ns}


def get_memory(mid: str) -> Optional[Dict[str, Any]]:
    return _load()["memories"].get(str(mid))


def list_memories(user_id: str = "default", limit: int = 50) -> List[Dict[str, Any]]:
    ns = _namespace(user_id)
    rows = [m for m in _load()["memories"].values() if m.get("namespace") == ns]
    rows.sort(key=lambda m: -float(m.get("updated", 0)))
    return rows[:max(1, min(int(limit), 200))]


def search_memories(query: str, user_id: str = "default", limit: int = 10) -> List[Dict[str, Any]]:
    """Upstream store.asearch(("memories", user_id), query, limit) equivalent."""
    from brain.langmem_memory import _score_rows  # reuse shared retrieval math
    rows = list_memories(user_id, 500)
    out = _score_rows(query, rows)[:max(1, min(int(limit), 50))]
    for r in out:
        r["similarity"] = r["score"]
    return out


def format_memories(memories: List[Dict[str, Any]]) -> str:
    """Upstream prompt block: [key]: value (similarity: score)."""
    if not memories:
        return ""
    lines = []
    for m in memories:
        sim = m.get("similarity", m.get("score", 0))
        line = f"[{m.get('id', '?')}]: {m.get('content', '')} (similarity: {sim})"
        if m.get("context"):
            line += f" (context: {m['context']})"
        lines.append(line)
    return "\n".join(lines)


def memory_context(query: str, user_id: str = "default", limit: int = 10) -> str:
    formatted = format_memories(search_memories(query, user_id, limit))
    return f"<memories>\n{formatted}\n</memories>" if formatted else ""


def forget_memory(mid: str, confirm: str = "") -> Dict[str, Any]:
    s = _load()
    m = s["memories"].get(str(mid))
    if not m:
        return {"ok": False, "error": "unknown memory id"}
    if str(confirm).casefold() not in ("yes", "confirm", "haan"):
        return {"ok": False, "dry_run": True, "id": mid,
                "hint": 'confirm="yes" se delete karein'}
    s["memories"].pop(str(mid), None)
    _save(s)
    _audit("forget_memory", {"id": mid}, "memory removed")
    return {"ok": True, "id": mid, "deleted": True}


def build_system_prompt(ctx: Context, user_info: str = "") -> str:
    template = ctx.system_prompt or DEFAULT_SYSTEM_PROMPT
    try:
        return template.format(user_info=user_info,
                               time=time.strftime("%Y-%m-%dT%H:%M:%S"))
    except (KeyError, ValueError):
        return template + "\n" + user_info


def _tool_spec() -> Dict[str, Any]:
    return {
        "name": "upsert_memory",
        "description": ("Upsert a memory. If it conflicts with an existing "
                        "memory, UPDATE it by passing memory_id — never "
                        "create two memories that are the same."),
        "parameters": {
            "content": "main fact (str)",
            "context": "additional context (str)",
            "memory_id": "ONLY when updating an existing memory (str)",
        },
    }


def _default_responder(state: State, ctx: Context,
                       system_prompt: str, tools: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Offline ReAct responder: tool call on save cues, else a short reply."""
    last = state.messages[-1] if state.messages else {"role": "user", "content": ""}
    content = str(last.get("content", "")) if isinstance(last, dict) else ""
    if last.get("role") == "tool":
        return {"text": "✅ Memory save ho gaya. Aur kuch batayein?"}
    for rx in _SAVE_CUES:
        m = rx.search(content)
        if m:
            fact = re.split(r"[.!?\n]", m.group(1), maxsplit=1)[0].strip(".,;: ")
            if len(fact) >= 3:
                return {"tool_calls": [{
                    "name": "upsert_memory",
                    "args": {"content": fact,
                             "context": "from conversation with " + _user(ctx.user_id)},
                    "id": uuid.uuid4().hex[:12],
                }]}
    recalled = search_memories(content, ctx.user_id, limit=3)
    if recalled:
        return {"text": "Yaad hai: " + "; ".join(r["content"][:90] for r in recalled)}
    return {"text": "Samajh gaya. (koi purani memory nahi mili)"}


def call_model(state: State, ctx: Optional[Context] = None,
               responder: Optional[Callable] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Upstream call_model: retrieve memories -> prompt -> LLM/tool call."""
    ctx = ctx or Context()
    recent = " ".join(str(m.get("content", "")) for m in state.messages[-3:]
                      if isinstance(m, dict))
    user_info = memory_context(recent or "memory", ctx.user_id)
    prompt = build_system_prompt(ctx, user_info)
    out = (responder or _default_responder)(state, ctx, prompt, [_tool_spec()]) or {}
    msg: Dict[str, Any] = {"role": "assistant", "content": str(out.get("text", ""))}
    if out.get("tool_calls"):
        msg["tool_calls"] = out["tool_calls"]
    return {"messages": [msg]}


def store_memory(state: State, ctx: Optional[Context] = None) -> Dict[str, List[Dict[str, Any]]]:
    """Upstream store_memory: execute all tool calls, return confirmations."""
    ctx = ctx or Context()
    last = state.messages[-1] if state.messages else {}
    results = []
    for tc in (last.get("tool_calls", []) if isinstance(last, dict) else []):
        args = dict(tc.get("args") or {})
        r = upsert_memory(args.get("content", ""), args.get("context", ""),
                          ctx.user_id, args.get("memory_id", ""))
        results.append({"role": "tool", "tool_call_id": tc.get("id", ""),
                        "content": (f"Stored memory {r['id']}" if r.get("ok")
                                    else f"Failed: {r.get('error')}")})
    return {"messages": results}


def route_message(state: State) -> str:
    """Upstream route_message: tool calls -> store_memory, else END."""
    if not state.messages:
        return END
    last = state.messages[-1]
    if isinstance(last, dict) and last.get("tool_calls"):
        return "store_memory"
    return END


def describe_graph() -> Dict[str, Any]:
    return {
        "name": "MemoryAgent", "version": VERSION, "license": LICENSE,
        "nodes": ["call_model", "store_memory"],
        "edges": [["__start__", "call_model"],
                  ["call_model", "store_memory", "has tool_calls"],
                  ["call_model", END, "no tool_calls"],
                  ["store_memory", "call_model"]],
        "tools": [_tool_spec()],
    }


def run_graph(messages: List[Dict[str, Any]], ctx: Optional[Context] = None,
              responder: Optional[Callable] = None,
              max_turns: int = MAX_TURNS) -> State:
    """Run the ReAct loop to completion (never raises on responder errors)."""
    ctx = ctx or Context()
    state = State(messages=[dict(m) for m in messages])
    for _ in range(max(1, min(int(max_turns), 32))):
        try:
            state.messages.extend(call_model(state, ctx, responder)["messages"])
        except Exception as exc:
            state.messages.append({"role": "assistant",
                                   "content": f"❌ call_model: {exc}"})
            break
        if route_message(state) == END:
            break
        state.messages.extend(store_memory(state, ctx)["messages"])
    return state


def graph_stats() -> Dict[str, Any]:
    s = _load()
    users: Dict[str, int] = {}
    for m in s["memories"].values():
        ns = m.get("namespace", "memories/default")
        uid = ns.split("/", 1)[-1] if "/" in ns else "default"
        users[uid] = users.get(uid, 0) + 1
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "memories": len(s["memories"]), "users": users,
            "state": str(state_path())}


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def check_view() -> str:
    g = graph_stats()
    return (f"🧠 MEMORY AGENT {VERSION} [{LICENSE}]\n"
            f"   memories={g['memories']} users={g['users']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def tool_memory_agent(op: str = "check", text: str = "", user_id: str = "default",
                      query: str = "", limit: int = 5, memory_id: str = "",
                      context: str = "", confirm: str = "") -> str:
    """Registry tool `memory_agent` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(graph_stats(), indent=2, ensure_ascii=False)
        if o == "users":
            return json.dumps(graph_stats()["users"], indent=2, ensure_ascii=False)
        if o == "list":
            rows = list_memories(user_id, limit)
            if not rows:
                return "🧠 memory: khaali"
            return "\n".join(f"  • [{r['id'][:12]}] {r['content'][:140]}" for r in rows)
        if o == "get":
            r = get_memory(memory_id)
            return json.dumps(r, indent=2, ensure_ascii=False) if r else "❌ unknown memory id"
        if o in ("save", "upsert"):
            r = upsert_memory(text, context, user_id, memory_id)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "search":
            rows = search_memories(query or text, user_id, limit)
            if not rows:
                return "🧠 memory search: koi match nahi"
            return "\n".join(f"  • [{r['id'][:12]}|{r['similarity']}] {r['content'][:140]}" for r in rows)
        if o == "context":
            return memory_context(query or text, user_id, limit) or "🧠 memory context: khaali"
        if o == "chat":
            st = run_graph([{"role": "user", "content": text}], Context(user_id=user_id))
            last = st.messages[-1] if st.messages else {}
            return f"🧠 chat ({len(st.messages)} msgs): {last.get('content', '')}"
        if o in ("graph", "describe"):
            return json.dumps(describe_graph(), indent=2, ensure_ascii=False)
        if o == "forget":
            r = forget_memory(memory_id, confirm)
            return json.dumps(r, indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ memory_agent %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_memory_agent_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() not in ("memoryagent", "memory_agent"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_memory_agent("stats")
    if sub == "users":
        return tool_memory_agent("users")
    if sub == "list":
        return tool_memory_agent("list", user_id=rest or "default")
    if sub == "get":
        return tool_memory_agent("get", memory_id=rest)
    if sub == "save":
        # `memoryagent save <content> [--user UID] [--context CTX] [--id ID]`
        split = t.split(maxsplit=2)
        full = split[2].strip() if len(split) > 2 else ""
        u_opt = re.search(r"\s--user\s+(\S+)", full)
        c_opt = re.search(r"\s--context\s+(.+?)(?=\s--(?:user|id)\s|\s*$)", full)
        i_opt = re.search(r"\s--id\s+(\S+)", full)
        uid = u_opt.group(1) if u_opt else "default"
        ctx = c_opt.group(1).strip() if c_opt else ""
        mid = i_opt.group(1) if i_opt else ""
        content = re.sub(r"\s--context\s+.+?(?=\s--(?:user|id)\s|\s*$)", "", full)
        content = re.sub(r"\s--user\s+\S+", "", content)
        content = re.sub(r"\s--id\s+\S+", "", content).strip()
        return tool_memory_agent("save", text=content, user_id=uid,
                                 context=ctx, memory_id=mid)
    if sub == "search":
        return tool_memory_agent("search", query=rest, user_id=extra or "default",
                                 limit=int(more) if more.isdigit() else 5)
    if sub == "context":
        return tool_memory_agent("context", query=rest, user_id=extra or "default")
    if sub == "chat":
        return tool_memory_agent("chat", text=rest, user_id=extra or "default")
    if sub in ("graph", "describe"):
        return tool_memory_agent("graph")
    if sub == "forget":
        return tool_memory_agent("forget", memory_id=rest,
                                 confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "audit":
        return tool_memory_agent("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
