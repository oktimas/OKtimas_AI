"""Supermemory Layer v1.0 — brain/supermemory_layer.py

Feature adopted: supermemoryai/supermemory (**MIT**, LICENSE verbatim +
ORIGIN.md in `external/supermemory/`). Supermemory = memory + context engine:
auto fact extraction, always-fresh user profiles (static facts + dynamic
recent context), hybrid search (RAG docs + personalized memory), contradiction
resolution and automatic forgetting of expired facts.

Native house port (stdlib-only, offline, no API key / cloud / embeddings):

  * add(content, container_tag)   — deterministic fact extraction + storage
  * profile(container_tag, q)     — {static: [...], dynamic: [...], results: [...]}
  * search(q, container_tag, mode)— hybrid | memories | documents
  * context(container_tag, q)     — ready-to-inject profile block
  * contradiction resolution      — "I don't like X" supersedes "I like X"
  * automatic forgetting          — dated/temporal facts expire when past
  * documents                     — separate doc store for RAG-style search
  * settings                      — extraction toggles + chunk size
  * MCP-style ops                 — memory / recall / context

Tool bridge + command dispatcher + redacted audit included.
Commands (`supermemory ...`): check | stats | add <text> [container]
| profile [container] [q] | context [container] [q]
| search <query> [container] [mode] | documents [container]
| expire | forget <id> (confirm=yes) | settings [json] | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/supermemoryai/supermemory"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "supermemory_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "supermemory_audit.jsonl"

MAX_TEXT = 200_000
MAX_ITEMS = 10_000
DYNAMIC_WINDOW = 7 * 86400

_USAGE = ("supermemory: check | stats | add <text> [container] | "
          "profile [container] [q] | context [container] [q] | "
          "search <query> [container] [mode] | documents [container] | "
          "expire | forget <id> confirm=yes | settings [json] | audit [n]")

_FACT_CUES = [
    re.compile(r"\b(?:i\s+)?(?:prefer|like|love|want|need|use)\s+(.+)", re.I),
    re.compile(r"\bmy\s+name\s+is\s+(.+)", re.I),
    re.compile(r"\b(?:always|never)\s+(.+)", re.I),
    re.compile(r"\bremember\s+(?:that\s+)?(?:i\s+)?(.+)", re.I),
    re.compile(r"\b(?:i\s+)?(?:am|work as|live in|based in)\s+(.+)", re.I),
]
_NEGATION = re.compile(r"\b(?:don'?t|do not|not|never|stopped|no longer)\b", re.I)
_TEMPORAL = re.compile(
    r"\b(today|tonight|tomorrow|yesterday|next\s+week|next\s+month|"
    r"this\s+(?:week|month|year)|exam|deadline|\d{4}-\d{2}-\d{2})\b", re.I)

_STOP = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "in",
         "and", "or", "for", "on", "with", "at", "by", "it", "this", "that"}


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_SUPERMEMORY_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_SUPERMEMORY_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_seq": 1, "memories": {},
            "documents": {}, "containers": {},
            "settings": {"extraction": True, "auto_forget": True,
                         "dynamic_window_days": 7}}


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    for k, v in _blank()["settings"].items():
        s["settings"].setdefault(k, v)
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
            tool="supermemory", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _container(tag: str) -> str:
    v = re.sub(r"[^\w\-]+", "_", str(tag or "default").strip().casefold()).strip("_")
    return v[:64] or "default"


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _norm_fact(text: str) -> str:
    return " ".join(str(text or "").casefold().split())


def _expiry(text: str) -> Optional[float]:
    t = str(text or "").casefold()
    now = time.time()
    if "tomorrow" in t or "tonight" in t:
        return now + 86400
    if "today" in t:
        return now + 43200
    if "next week" in t:
        return now + 7 * 86400
    if "next month" in t:
        return now + 30 * 86400
    m = re.search(r"\d{4}-\d{2}-\d{2}", t)
    if m:
        try:
            import datetime
            d = datetime.datetime.strptime(m.group(0), "%Y-%m-%d")
            return d.timestamp() + 86400
        except ValueError:
            pass
    return None


def _extract_facts(text: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for sentence in re.split(r"[.!?\n]+", str(text or "")):
        sentence = sentence.strip()
        if len(sentence) < 4:
            continue
        hit = False
        for rx in _FACT_CUES:
            m = rx.search(sentence)
            if m:
                fact = m.group(1).strip(" ,;:-")
                if len(fact) >= 3:
                    out.append({"content": fact,
                                "kind": "temporal" if _TEMPORAL.search(sentence) else "fact",
                                "expires": _expiry(sentence),
                                "negation": bool(_NEGATION.search(sentence))})
                    hit = True
                break
        if not hit and _TEMPORAL.search(sentence):
            out.append({"content": sentence[:300], "kind": "temporal",
                        "expires": _expiry(sentence), "negation": False})
    return out


class Supermemory:
    """Unified memory + context engine (house port)."""

    def add(self, content: str, container_tag: str = "default",
            metadata: Optional[Dict[str, Any]] = None,
            custom_id: str = "") -> Dict[str, Any]:
        text = str(content or "").strip()
        if len(text) < 3:
            return {"ok": False, "error": "content too short"}
        if len(text) > MAX_TEXT:
            return {"ok": False, "error": "content too large"}
        s = _load()
        container = _container(container_tag)
        s["containers"].setdefault(container, {"created": time.time(), "items": 0})
        extraction = bool(s["settings"].get("extraction", True))
        facts = _extract_facts(text) if extraction else [
            {"content": text, "kind": "fact", "expires": None, "negation": False}]
        if not facts:
            facts = [{"content": text[:500], "kind": "fact",
                      "expires": None, "negation": False}]
        created, superseded = [], 0
        for fact in facts:
            if len(s["memories"]) >= MAX_ITEMS:
                break
            mid = custom_id or ("sm%08x" % int(s["next_seq"]))
            if not custom_id:
                s["next_seq"] += 1
            norm = _norm_fact(fact["content"])
            # contradiction resolution: negation supersedes matching fact
            if fact["negation"]:
                for old_id, old in s["memories"].items():
                    if (old.get("container") == container and
                            not old.get("superseded") and
                            _jaccard_tokens(norm, _norm_fact(old.get("content", ""))) >= 0.2):
                        old["superseded"] = True
                        old["superseded_by"] = mid
                        superseded += 1
            s["memories"][mid] = {
                "id": mid, "container": container, "content": fact["content"],
                "kind": fact["kind"], "expires": fact["expires"],
                "tokens": _tokens(fact["content"]), "uses": 0,
                "created": time.time(), "updated": time.time(),
                "superseded": False, "superseded_by": "",
                "metadata": dict(metadata or {}), "source": "add",
            }
            created.append(mid)
        s["containers"][container]["items"] = sum(
            1 for m in s["memories"].values() if m.get("container") == container)
        _save(s)
        _audit("add", {"container": container, "facts": len(created),
                       "superseded": superseded})
        return {"ok": True, "container": container, "created": len(created),
                "ids": created, "superseded": superseded}

    def profile(self, container_tag: str = "default",
                q: str = "") -> Dict[str, Any]:
        """Static long-term facts + dynamic recent context + search results."""
        s = _load()
        container = _container(container_tag)
        if s["settings"].get("auto_forget", True):
            self.expire()
            s = _load()
        now = time.time()
        window = int(s["settings"].get("dynamic_window_days", 7)) * 86400
        static, dynamic = [], []
        for m in s["memories"].values():
            if m.get("container") != container or m.get("superseded"):
                continue
            item = {"id": m["id"], "content": m["content"],
                    "kind": m.get("kind", "fact")}
            if m.get("kind") == "temporal" or (now - float(m.get("created", 0))) < window:
                dynamic.append(item)
            else:
                static.append(item)
        results = self.search(q, container, "memories", 5) if q else []
        return {"ok": True, "container": container,
                "profile": {"static": static[:50], "dynamic": dynamic[:50]},
                "searchResults": results}

    def search(self, q: str, container_tag: str = "default",
               mode: str = "hybrid", limit: int = 5) -> List[Dict[str, Any]]:
        """Hybrid (memories + documents) | memories | documents."""
        from brain.langmem_memory import _score_rows
        s = _load()
        container = _container(container_tag)
        mode = str(mode or "hybrid").casefold()
        rows: List[Dict[str, Any]] = []
        if mode in ("hybrid", "memories"):
            rows += [dict(m) for m in s["memories"].values()
                     if m.get("container") == container and not m.get("superseded")]
        if mode in ("hybrid", "documents", "docs", "rag"):
            rows += [dict(d) for d in s["documents"].values()
                     if d.get("container") == container]
        scored = _score_rows(q, rows)[:max(1, min(int(limit), 50))]
        for r in scored:
            r["source_type"] = "document" if r.get("doc_id") else "memory"
        return scored

    def context(self, container_tag: str = "default", q: str = "",
                limit: int = 5) -> str:
        p = self.profile(container_tag, q)
        if not p["profile"]["static"] and not p["profile"]["dynamic"]:
            return ""
        lines = ["SUPERMEMORY CONTEXT:"]
        lines.append("  [static] " + "; ".join(
            x["content"][:80] for x in p["profile"]["static"][:10]))
        lines.append("  [dynamic] " + "; ".join(
            x["content"][:80] for x in p["profile"]["dynamic"][:10]))
        for r in p["searchResults"][:limit]:
            lines.append(f"  [{r['id'][:12]}|{r['score']}] {r['content'][:140]}")
        return "\n".join(lines)

    def documents(self, container_tag: str = "default", limit: int = 20) -> List[Dict[str, Any]]:
        s = _load()
        container = _container(container_tag)
        return [d for d in s["documents"].values()
                if d.get("container") == container][:limit]

    def add_document(self, content: str, container_tag: str = "default",
                     title: str = "") -> Dict[str, Any]:
        text = str(content or "").strip()
        if len(text) < 3:
            return {"ok": False, "error": "content too short"}
        if len(text) > MAX_TEXT:
            return {"ok": False, "error": "content too large"}
        s = _load()
        did = "doc%08x" % int(s["next_seq"])
        s["next_seq"] += 1
        s["documents"][did] = {"doc_id": did, "id": did,
                               "container": _container(container_tag),
                               "title": str(title or "")[:200],
                               "content": text, "tokens": _tokens(text),
                               "created": time.time()}
        _save(s)
        _audit("add_document", {"id": did, "chars": len(text)})
        return {"ok": True, "id": did}

    def expire(self) -> Dict[str, Any]:
        """Automatic forgetting: mark past-dated temporal memories expired."""
        s = _load()
        now = time.time()
        removed = 0
        for m in s["memories"].values():
            exp = m.get("expires")
            if exp and float(exp) <= now and not m.get("expired"):
                m["expired"] = True
                m["superseded"] = True
                removed += 1
        if removed:
            _save(s)
            _audit("expire", {"removed": removed}, "expired facts forgotten")
        return {"ok": True, "removed": removed}

    def forget(self, mid: str, confirm: str = "") -> Dict[str, Any]:
        s = _load()
        if str(mid) not in s["memories"]:
            return {"ok": False, "error": "unknown memory id"}
        if str(confirm).casefold() not in ("yes", "confirm", "haan"):
            return {"ok": False, "dry_run": True, "id": mid,
                    "hint": 'confirm="yes" se delete karein'}
        s["memories"].pop(str(mid), None)
        _save(s)
        _audit("forget", {"id": mid}, "memory removed")
        return {"ok": True, "id": mid, "deleted": True}

    def settings(self, patch: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        s = _load()
        if patch:
            for k, v in dict(patch).items():
                if k in s["settings"]:
                    s["settings"][k] = v
            _save(s)
        return dict(s["settings"])

    def stats(self) -> Dict[str, Any]:
        s = _load()
        return {"version": VERSION, "license": LICENSE, "source": SOURCE,
                "memories": len(s["memories"]), "documents": len(s["documents"]),
                "containers": len(s["containers"]),
                "superseded": sum(1 for m in s["memories"].values() if m.get("superseded")),
                "settings": dict(s["settings"]), "state": str(state_path())}


def _jaccard_tokens(a: str, b: str) -> float:
    sa, sb = set(_tokens(a)), set(_tokens(b))
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def check_view() -> str:
    g = Supermemory().stats()
    return (f"🧠 SUPERMEMORY {VERSION} [{LICENSE}]\n"
            f"   memories={g['memories']} docs={g['documents']} "
            f"containers={g['containers']} superseded={g['superseded']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def tool_supermemory(op: str = "check", text: str = "",
                     container: str = "default", q: str = "",
                     mode: str = "hybrid", limit: int = 5,
                     memory_id: str = "", confirm: str = "") -> str:
    """Registry tool `supermemory` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        cli = Supermemory()
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(cli.stats(), indent=2, ensure_ascii=False)
        if o in ("add", "memory"):
            r = cli.add(text, container)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "profile":
            return json.dumps(cli.profile(container, q or text), indent=2, ensure_ascii=False)[:10000]
        if o == "context":
            return cli.context(container, q or text, limit) or "🧠 context: khaali"
        if o in ("recall", "search"):
            rows = cli.search(q or text, container, mode, limit)
            if not rows:
                return "🧠 search: koi match nahi"
            return "\n".join(f"  • [{r['id'][:12]}|{r['score']}|{r.get('source_type')}] "
                             f"{r['content'][:140]}" for r in rows)
        if o == "documents":
            rows = cli.documents(container, limit)
            return json.dumps(rows, indent=2, ensure_ascii=False)[:10000] if rows else "🧠 documents: khaali"
        if o == "add_document":
            r = cli.add_document(text, container)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "expire":
            return "✅ " + json.dumps(cli.expire(), ensure_ascii=False)
        if o == "forget":
            return json.dumps(cli.forget(memory_id, confirm), indent=2, ensure_ascii=False)
        if o == "settings":
            return json.dumps(cli.settings(), indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ supermemory %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_supermemory_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() not in ("supermemory", "smem"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_supermemory("stats")
    if sub == "add":
        full = t.split(maxsplit=2)[2].strip() if len(t.split(maxsplit=2)) > 2 else ""
        c_opt = re.search(r"\s--container\s+(\S+)", full)
        container = c_opt.group(1) if c_opt else "default"
        content = re.sub(r"\s--container\s+\S+", "", full).strip()
        return tool_supermemory("add", text=content, container=container)
    if sub == "profile":
        return tool_supermemory("profile", container=rest or "default", q=extra)
    if sub == "context":
        return tool_supermemory("context", container=rest or "default", q=extra)
    if sub == "search":
        full = t.split(maxsplit=2)[2].strip() if len(t.split(maxsplit=2)) > 2 else ""
        c_opt = re.search(r"\s--container\s+(\S+)", full)
        m_opt = re.search(r"\s--mode\s+(\S+)", full)
        container = c_opt.group(1) if c_opt else "default"
        mode = m_opt.group(1) if m_opt else "hybrid"
        content = re.sub(r"\s--(?:container|mode)\s+\S+", "", full).strip()
        return tool_supermemory("search", text=content, container=container,
                                mode=mode)
    if sub == "documents":
        return tool_supermemory("documents", container=rest or "default")
    if sub == "expire":
        return tool_supermemory("expire")
    if sub == "forget":
        return tool_supermemory("forget", memory_id=rest,
                                confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "settings":
        return tool_supermemory("settings")
    if sub == "audit":
        return tool_supermemory("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
