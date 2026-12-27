"""LangMem Layer v1.0 — brain/langmem_memory.py

Feature adopted: langchain-ai/langmem (**MIT**, LICENSE verbatim + ORIGIN.md in
`external/langmem/`). LangMem = agents ko interactions se seekhne aur adapt
karne ka framework: teen memory types, agent-callable hot-path tools, aur
background manager jo memories extract/consolidate karta hai.

Upstream LLM-heavy stack (langchain + langgraph + openai/anthropic + trustcall)
ki jagah **stdlib-only house port** — offline, zero API key, pura local:

  * SEMANTIC   — facts / preferences  ("user prefers dark mode")
  * PROCEDURAL — rules / how-to       ("always cite sources")
  * EPISODIC   — events / interactions ("shipped login page v2 on Friday")

  * hot path   — `create_manage_memory_tool()` / `create_search_memory_tool()`
                 agent-callable tool factories (LangMem-style)
  * background — `extract_from_conversation()`, `consolidate()`, `reflect()`
  * namespaces — multi-agent / multi-user isolation
  * scoring    — BM25 + TF-IDF cosine (reuse from brain.cognee_memory — no dup)
  * audit      — redacted `super_guard.AuditLog` reuse

Commands (`langmem ...` — master_brain route + registry tool `langmem`):
    langmem check | stats | namespaces | list [kind] [ns]
    langmem add <kind> <text> [ns] | get <id>
    langmem update <id> <new-text> | delete <id> (confirm=yes)
    langmem search <query> [ns] [k] | context <query> [ns]
    langmem extract <conversation-json-or-text> [ns]
    langmem consolidate [ns] | reflect <feedback> [ns]
    langmem tools [ns]  (show generated tool specs)
    langmem audit [n]
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/langchain-ai/langmem"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "langmem_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "langmem_audit.jsonl"

MAX_TEXT = 100_000
MAX_MEMORIES = 5_000
KINDS = ("semantic", "procedural", "episodic")

_USAGE = ("langmem: check | stats | namespaces | list [kind] [ns] | "
          "add <text> [--kind semantic|procedural|episodic] [--ns namespace] | "
          "get <id> | update <id> <text> | delete <id> confirm=yes | "
          "search <query> [ns] [k] | context <query> [ns] | "
          "extract <text-or-json> [ns] | consolidate [ns] | "
          "reflect <feedback> [ns] | tools [ns] | audit")

# Deterministic extraction cues (upstream uses an LLM; we stay offline).
_SEMANTIC_CUES = [
    re.compile(r"\bremember\s+(?:that\s+)?(?:i\s+)?(.+)", re.I),
    re.compile(r"\bmy\s+name\s+is\s+(.+)", re.I),
    re.compile(r"\bi\s+(?:prefer|like|love|need|want|use|have)\s+(.+)", re.I),
    re.compile(r"\b(?:user|hassan)\s+(?:prefers|likes|uses|needs)\s+(.+)", re.I),
]
_PROCEDURAL_CUES = [
    re.compile(r"\balways\s+(.+)", re.I),
    re.compile(r"\bnever\s+(.+)", re.I),
    re.compile(r"\bwhen\s+(.+?)\s*,\s*(?:then\s+)?(.+)", re.I),
    re.compile(r"\buse\s+(.+?)\s+for\s+(.+)", re.I),
]
_EPISODIC_CUES = [
    re.compile(r"\b(?:decided|shipped|completed|finished|launched|agreed|"
               r"failed|fixed|deployed|released)\b", re.I),
    re.compile(r"\bdeadline\b|\bQ[1-4]\b|\b\d{1,2}(?:st|nd|rd|th)?\s+"
               r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", re.I),
]


# ─────────────────────────────────────────────────────────────────────────────
# state / helpers
# ─────────────────────────────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGMEM_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LANGMEM_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_id": 1, "memories": {}, "namespaces": {}}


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
            tool="langmem", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _ns(namespace: str) -> str:
    """Slug each '/'-separated segment; block traversal + empty namespaces."""
    parts = []
    for seg in str(namespace or "memories").split("/"):
        v = re.sub(r"[^\w\-]+", "_", seg.strip().casefold()).strip("_")
        if v and v not in (".", ".."):
            parts.append(v[:48])
    return "/".join(parts[:6]) or "memories"


def _kind(kind: str) -> str:
    k = str(kind or "semantic").strip().casefold()
    return k if k in KINDS else "semantic"


def _tokens(text: str) -> List[str]:
    # Reuse Cognee's tokenizer (same stopword policy — no duplicate logic).
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _score_rows(query: str, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """BM25 + TF-IDF cosine + light usage boost. Reuses Cognee math helpers."""
    from brain.cognee_memory import _bm25, _cosine
    q = _tokens(query)
    if not q or not rows:
        return []
    qc = Counter(q)
    df: Counter = Counter()
    for r in rows:
        df.update(set(r.get("tokens", [])))
    N = len(rows) + 1
    vocab = set(q) | {w for r in rows for w in r.get("tokens", [])}
    idf = {w: math.log((N - df[w] + 0.5) / (df[w] + 0.5) + 1.0)
           for w in vocab}
    lens = [len(r.get("tokens", [])) for r in rows]
    avg = sum(lens) / len(lens) if lens else 1.0
    out = []
    for r in rows:
        counts = Counter(r.get("tokens", []))
        bm = _bm25(qc, counts, idf, len(counts), avg)
        cs = _cosine(qc, counts, idf)
        boost = min(float(r.get("uses", 0)), 10) * 0.01
        score = 0.5 * min(bm, 5) / 5 + 0.5 * cs + boost
        if score > 0:
            out.append({**r, "score": round(score, 4)})
    out.sort(key=lambda x: -x["score"])
    return out


# ─────────────────────────────────────────────────────────────────────────────
# core memory operations (LangMem functional core)
# ─────────────────────────────────────────────────────────────────────────────
def add_memory(text: str, kind: str = "semantic", namespace: str = "memories",
               source: str = "manual") -> Dict[str, Any]:
    """Store one memory (hot path `manage_memory` create)."""
    text = str(text or "").strip()
    if len(text) < 3:
        return {"ok": False, "error": "text too short"}
    if len(text) > MAX_TEXT:
        return {"ok": False, "error": "text too large"}
    s = _load()
    if len(s["memories"]) >= MAX_MEMORIES:
        return {"ok": False, "error": "memory cap reached"}
    k, ns = _kind(kind), _ns(namespace)
    toks = _tokens(text)
    tset = set(toks)
    for mid, m in s["memories"].items():
        if m.get("namespace") == ns and m.get("kind") == k and \
                set(m.get("tokens", [])) == tset:
            m["uses"] = int(m.get("uses", 0)) + 1
            m["updated"] = time.time()
            _save(s)
            return {"ok": True, "id": mid, "duplicate": True,
                    "uses": m["uses"], "kind": k, "namespace": ns}
    mid = "m%08x" % int(s["next_id"])
    s["next_id"] += 1
    s["memories"][mid] = {
        "id": mid, "kind": k, "text": text, "namespace": ns,
        "source": source, "tokens": toks, "uses": 0,
        "created": time.time(), "updated": time.time(),
    }
    s["namespaces"].setdefault(ns, {"created": time.time(), "count": 0})
    s["namespaces"][ns]["count"] = sum(
        1 for m in s["memories"].values() if m.get("namespace") == ns)
    _save(s)
    _audit("add_memory", {"id": mid, "kind": k, "namespace": ns,
                          "chars": len(text)})
    return {"ok": True, "id": mid, "kind": k, "namespace": ns,
            "duplicate": False}


def get_memory(mid: str) -> Optional[Dict[str, Any]]:
    return _load()["memories"].get(str(mid))


def update_memory(mid: str, text: str) -> Dict[str, Any]:
    s = _load()
    m = s["memories"].get(str(mid))
    if not m:
        return {"ok": False, "error": "unknown memory id"}
    text = str(text or "").strip()
    if len(text) < 3:
        return {"ok": False, "error": "text too short"}
    m["text"] = text
    m["tokens"] = _tokens(text)
    m["updated"] = time.time()
    _save(s)
    _audit("update_memory", {"id": mid, "chars": len(text)})
    return {"ok": True, "id": mid, "text": text}


def delete_memory(mid: str) -> Dict[str, Any]:
    """Low-risk local delete (audited). Tool bridge requires confirm=yes."""
    s = _load()
    m = s["memories"].pop(str(mid), None)
    if not m:
        return {"ok": False, "error": "unknown memory id"}
    ns = m.get("namespace", "memories")
    if ns in s["namespaces"]:
        s["namespaces"][ns]["count"] = sum(
            1 for x in s["memories"].values() if x.get("namespace") == ns)
    _save(s)
    _audit("delete_memory", {"id": mid, "namespace": ns})
    return {"ok": True, "id": mid, "deleted": True}


def list_memories(kind: str = "", namespace: str = "", limit: int = 50) -> List[Dict[str, Any]]:
    s = _load()
    k = _kind(kind) if kind else ""
    ns = _ns(namespace) if namespace else ""
    rows = [m for m in s["memories"].values()
            if (not k or m.get("kind") == k) and (not ns or m.get("namespace") == ns)]
    rows.sort(key=lambda m: -float(m.get("updated", 0)))
    return rows[:max(1, min(int(limit), 200))]


def search_memory(query: str, namespace: str = "", kind: str = "",
                  k: int = 5) -> List[Dict[str, Any]]:
    """LangMem hot-path `search_memory` — scoped semantic lookup."""
    ns = _ns(namespace) if namespace else ""
    kd = _kind(kind) if kind else ""
    rows = [m for m in _load()["memories"].values()
            if (not ns or m.get("namespace") == ns) and
            (not kd or m.get("kind") == kd)]
    return _score_rows(query, rows)[:max(1, min(int(k), 50))]


def hot_path_context(query: str, namespace: str = "", limit: int = 4) -> str:
    rows = search_memory(query, namespace, k=limit)
    if not rows:
        return ""
    lines = ["LANGMEM MEMORY CONTEXT:"]
    for r in rows:
        lines.append(f"  [{r['id']} | {r['kind']} | {r['namespace']} | "
                     f"{r['score']}] {r['text'][:200]}")
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# background manager (extraction / consolidation / reflection)
# ─────────────────────────────────────────────────────────────────────────────
def _messages(conversation: Any) -> List[Dict[str, str]]:
    if isinstance(conversation, str):
        txt = conversation.strip()
        if txt.startswith("[") or txt.startswith("{"):
            try:
                data = json.loads(txt)
            except Exception:
                data = None
            if data is not None:
                conversation = data
        else:
            return [{"role": "user", "content": txt}]
    if isinstance(conversation, dict):
        conversation = [conversation]
    out = []
    if isinstance(conversation, list):
        for item in conversation:
            if isinstance(item, dict):
                out.append({"role": str(item.get("role", "user")),
                            "content": str(item.get("content", ""))})
            else:
                out.append({"role": "user", "content": str(item)})
    return [m for m in out if m["content"].strip()]


def extract_from_conversation(conversation: Any,
                              namespace: str = "memories") -> Dict[str, Any]:
    """Background manager: deterministic extraction into the 3 memory kinds."""
    msgs = _messages(conversation)
    if not msgs:
        return {"ok": False, "error": "no conversation content"}
    ns = _ns(namespace)
    made: List[Dict[str, Any]] = []
    for msg in msgs:
        content = msg["content"].strip()
        # episodic: record the event itself (short, attributed)
        for rx in _EPISODIC_CUES:
            if rx.search(content):
                r = add_memory(f"[{msg['role']}] {content[:300]}",
                               "episodic", ns, source="extract")
                if r.get("ok"):
                    made.append(r)
                break
        # semantic: preferences / facts
        for rx in _SEMANTIC_CUES:
            m = rx.search(content)
            if m:
                fact = re.split(r"[.!?\n]", m.group(1), maxsplit=1)[0]
                fact = fact.strip().strip(".,;:")
                if len(fact) >= 3:
                    r = add_memory(fact, "semantic", ns, source="extract")
                    if r.get("ok"):
                        made.append(r)
                break
        # procedural: rules
        for rx in _PROCEDURAL_CUES:
            m = rx.search(content)
            if m:
                rule = " ".join(g.strip().strip(".,;:") for g in m.groups() if g)
                if len(rule) >= 3:
                    r = add_memory(rule, "procedural", ns, source="extract")
                    if r.get("ok"):
                        made.append(r)
                break
    _audit("extract_from_conversation", {"namespace": ns, "messages": len(msgs),
                                         "extracted": len(made)})
    by_kind: Counter = Counter(r["kind"] for r in made if r.get("ok"))
    return {"ok": True, "namespace": ns, "messages": len(msgs),
            "extracted": len(made), "by_kind": dict(by_kind), "ids": [r.get("id") for r in made]}


def consolidate(namespace: str = "") -> Dict[str, Any]:
    """Background consolidation: dedupe + reinforce + episodic -> semantic."""
    s = _load()
    ns = _ns(namespace) if namespace else ""
    rows = [m for m in s["memories"].values()
            if not ns or m.get("namespace") == ns]
    merged, reinforced, promoted = 0, 0, 0
    # 1) exact token-set duplicates -> keep newest, delete others
    seen: Dict[tuple, str] = {}
    for m in sorted(rows, key=lambda x: -float(x.get("updated", 0))):
        key = (m.get("kind"), m.get("namespace"), frozenset(m.get("tokens", [])))
        if key in seen:
            keep = seen[key]
            s["memories"][keep]["uses"] = int(s["memories"][keep].get("uses", 0)) + 1
            s["memories"].pop(m["id"], None)
            merged += 1
        else:
            seen[key] = m["id"]
    # 2) repeated procedural rules reinforce each other
    procs: Dict[str, List[Dict[str, Any]]] = {}
    for m in s["memories"].values():
        if m.get("kind") == "procedural":
            procs.setdefault(" ".join(m.get("tokens", [])[:6]), []).append(m)
    for group in procs.values():
        if len(group) > 1:
            group.sort(key=lambda x: -float(x.get("uses", 0)))
            keep = group[0]
            for m in group[1:]:
                keep["uses"] = int(keep.get("uses", 0)) + 1
                s["memories"].pop(m["id"], None)
                reinforced += 1
    # 3) episode clusters -> one durable semantic lesson (no deletion)
    eps = [m for m in s["memories"].values() if m.get("kind") == "episodic"]
    if len(eps) >= 3:
        latest = sorted(eps, key=lambda x: -float(x.get("updated", 0)))[:3]
        digest = "Lesson from recent episodes: " + "; ".join(
            str(m["text"])[:120] for m in latest)
        r = add_memory(digest, "semantic", ns or "memories", source="consolidate")
        if r.get("ok"):
            promoted = 1
            s = _load()
    _save(s)
    _audit("consolidate", {"namespace": ns, "merged": merged,
                           "reinforced": reinforced, "promoted": promoted})
    return {"ok": True, "namespace": ns, "merged": merged,
            "reinforced": reinforced, "promoted": promoted}


def reflect(feedback: str, namespace: str = "memories") -> Dict[str, Any]:
    """Turn feedback into a durable rule (upstream: prompt improvement loop)."""
    fb = str(feedback or "").strip()
    if len(fb) < 3:
        return {"ok": False, "error": "feedback too short"}
    kind = "procedural" if re.match(r"^(always|never|when|use|do not|should)\b", fb, re.I) else "semantic"
    return add_memory(fb, kind, namespace, source="reflect")


# ─────────────────────────────────────────────────────────────────────────────
# agent-callable tool factories (LangMem hot path)
# ─────────────────────────────────────────────────────────────────────────────
def create_manage_memory_tool(namespace: str = "memories") -> Dict[str, Any]:
    """LangMem-style factory: a callable the agent can use to manage memory."""
    ns = _ns(namespace)

    def _call(op: str = "create", text: str = "", memory_id: str = "",
              kind: str = "semantic") -> Dict[str, Any]:
        o = str(op or "create").casefold()
        if o in ("create", "add", "remember"):
            return add_memory(text, kind, ns, source="agent_tool")
        if o in ("update", "replace"):
            return update_memory(memory_id, text)
        if o in ("delete", "forget"):
            return delete_memory(memory_id)
        if o in ("list", "get"):
            return {"ok": True, "memories": list_memories(kind, ns)}
        return {"ok": False, "error": "op: create|update|delete|list"}

    return {"name": "manage_memory", "namespace": ns, "callable": _call,
            "description": "Create/update/delete/list memories in namespace " + ns}


def create_search_memory_tool(namespace: str = "memories") -> Dict[str, Any]:
    ns = _ns(namespace)

    def _call(query: str = "", k: int = 5) -> List[Dict[str, Any]]:
        return search_memory(query, ns, k=k)

    return {"name": "search_memory", "namespace": ns, "callable": _call,
            "description": "Search memories in namespace " + ns}


# ─────────────────────────────────────────────────────────────────────────────
# inspection / bridges
# ─────────────────────────────────────────────────────────────────────────────
def graph_stats() -> Dict[str, Any]:
    s = _load()
    by_kind: Counter = Counter(m.get("kind") for m in s["memories"].values())
    return {
        "version": VERSION, "license": LICENSE, "source": SOURCE,
        "memories": len(s["memories"]), "namespaces": len(s["namespaces"]),
        "by_kind": dict(by_kind), "state": str(state_path()),
    }


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def check_view() -> str:
    g = graph_stats()
    return (f"🧠 LANGMEM {VERSION} [{LICENSE}]\n"
            f"   memories={g['memories']} namespaces={g['namespaces']} "
            f"kinds={g['by_kind']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def tool_langmem(op: str = "check", text: str = "", kind: str = "semantic",
                 namespace: str = "memories", query: str = "", limit: int = 5,
                 memory_id: str = "", confirm: str = "") -> str:
    """Registry tool `langmem` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(graph_stats(), indent=2, ensure_ascii=False)
        if o == "namespaces":
            s = _load()
            return json.dumps(s["namespaces"], indent=2, ensure_ascii=False)
        if o == "list":
            rows = list_memories(kind, namespace, limit)
            if not rows:
                return "🧠 langmem: khaali"
            return "\n".join(f"  • [{r['id']}|{r['kind']}|{r['namespace']}] "
                             f"{r['text'][:120]}" for r in rows)
        if o == "add":
            r = add_memory(text, kind, namespace, "tool")
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "get":
            r = get_memory(memory_id)
            return json.dumps(r, indent=2, ensure_ascii=False) if r else "❌ unknown memory id"
        if o == "update":
            r = update_memory(memory_id, text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "delete":
            if str(confirm).casefold() not in ("yes", "confirm", "haan"):
                return ("⚠️ DRY-RUN delete: memory " + memory_id +
                        " hatayi jayegi. confirm=\"yes\" bhejo.")
            r = delete_memory(memory_id)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "search":
            rows = search_memory(query or text, namespace, k=limit)
            if not rows:
                return "🧠 langmem search: koi match nahi"
            return "\n".join(f"  • [{r['id']}|{r['kind']}|{r['score']}] {r['text'][:140]}" for r in rows)
        if o == "context":
            return hot_path_context(query or text, namespace, limit) or "🧠 context: kuch nahi mila"
        if o == "extract":
            r = extract_from_conversation(text, namespace)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "consolidate":
            r = consolidate(namespace)
            return "✅ " + json.dumps(r, ensure_ascii=False)
        if o == "reflect":
            r = reflect(text, namespace)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "tools":
            man = create_manage_memory_tool(namespace)
            srch = create_search_memory_tool(namespace)
            return json.dumps({"manage": {k: v for k, v in man.items() if k != "callable"},
                               "search": {k: v for k, v in srch.items() if k != "callable"}},
                              indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ langmem %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_langmem_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "langmem":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_langmem("stats")
    if sub == "namespaces":
        return tool_langmem("namespaces")
    if sub == "list":
        return tool_langmem("list", kind=rest, namespace=extra)
    if sub == "add":
        # `langmem add <text> [--kind K] [--ns NS]` — flags optional,
        # text = sab kuch baqi (spaces sahit).
        full = t[len("langmem add"):].strip()
        k_opt = re.search(r"\s--kind\s+(\S+)", full)
        n_opt = re.search(r"\s--ns\s+(\S+)", full)
        kind = k_opt.group(1) if k_opt else "semantic"
        namespace = n_opt.group(1) if n_opt else "memories"
        text = re.sub(r"\s--(?:kind|ns)\s+\S+", "", full).strip()
        return tool_langmem("add", text=text, kind=kind, namespace=namespace)
    if sub == "get":
        return tool_langmem("get", memory_id=rest)
    if sub == "update":
        return tool_langmem("update", memory_id=rest, text=extra)
    if sub == "delete":
        return tool_langmem("delete", memory_id=rest,
                            confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "search":
        return tool_langmem("search", query=rest, namespace=extra,
                            limit=int(more) if more.isdigit() else 5)
    if sub == "context":
        return tool_langmem("context", query=rest, namespace=extra)
    if sub == "extract":
        return tool_langmem("extract", text=rest, namespace=extra or "memories")
    if sub == "consolidate":
        return tool_langmem("consolidate", namespace=rest)
    if sub == "reflect":
        return tool_langmem("reflect", text=rest, namespace=extra or "memories")
    if sub == "tools":
        return tool_langmem("tools", namespace=rest)
    if sub == "audit":
        return tool_langmem("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
