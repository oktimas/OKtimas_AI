"""A-MEM Layer v1.0 — brain/amem_memory.py

Feature adopted: agiresearch/A-mem (**MIT**, LICENSE verbatim + ORIGIN.md in
`external/amem/`). A-MEM = agentic memory with Zettelkasten principles:
notes carry structured attributes (content, tags, context, keywords, category,
timestamp), new notes get linked to related ones, and memories **evolve**
(metadata/context refined) as the network grows.

Native house port (stdlib-only, offline, no ChromaDB/LLM key):

  * Note          — id/content/tags/keywords/context/category/timestamp/links
  * add_note()    — deterministic note generation + related-note linking +
                    automatic evolution of neighbours
  * read() / update() / delete() / search_agentic()
  * evolve()      — explicit evolution pass (tags + context + links)
  * graph()       — inspect the interconnected knowledge network
  * shared BM25 + TF-IDF retrieval (Cognee/LangMem reuse)
  * redacted audit (super_guard.AuditLog reuse)

Commands (`amem ...`): check | stats | add <text> [tags-csv] [category]
| read <id> | search <query> [k] | update <id> <text> | evolve [id]
| links [id] | graph | forget <id> confirm=yes | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/agiresearch/A-mem"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "amem_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "amem_audit.jsonl"

MAX_TEXT = 100_000
MAX_NOTES = 10_000
MAX_LINKS_PER_NOTE = 8

_USAGE = ("amem: check | stats | add <text> [tags-csv] [category] | "
          "read <id> | search <query> [k] | update <id> <text> | "
          "evolve [id] | links [id] | graph | forget <id> confirm=yes | audit")

_STOP_EXTRA = {"this", "that", "with", "from", "have", "about", "your",
               "please", "would", "could", "should"}


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_AMEM_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_AMEM_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "next_seq": 1, "notes": {}, "links": []}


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
            tool="amem", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return [t for t in _tok(text) if t not in _STOP_EXTRA]


def _keywords(text: str, limit: int = 6) -> List[str]:
    toks = _tokens(text)
    freq: Dict[str, int] = {}
    for t in toks:
        freq[t] = freq.get(t, 0) + 1
    # stable: frequency desc, then alphabetical
    return [w for w, _ in sorted(freq.items(), key=lambda x: (-x[1], x[0]))[:limit]]


def _jaccard(a: Iterable[str], b: Iterable[str]) -> float:
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _normal_timestamp(value: str) -> str:
    raw = str(value or "").strip()
    if re.fullmatch(r"\d{12}", raw):
        return raw
    return time.strftime("%Y%m%d%H%M")


@dataclass
class Note:
    """A Zettelkasten-style memory note with structured attributes."""
    id: str
    content: str
    tags: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    context: str = ""
    category: str = "general"
    timestamp: str = ""
    links: List[str] = field(default_factory=list)
    created: float = field(default_factory=time.time)
    updated: float = field(default_factory=time.time)
    uses: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {"id": self.id, "content": self.content, "tags": list(self.tags),
                "keywords": list(self.keywords), "context": self.context,
                "category": self.category, "timestamp": self.timestamp,
                "links": list(self.links), "created": self.created,
                "updated": self.updated, "uses": self.uses}


class AgenticMemorySystem:
    """Zettelkasten-style agentic memory with linking + evolution."""

    def add_note(self, content: str, tags: Optional[Iterable[str]] = None,
                 category: str = "general", timestamp: str = "",
                 evolve: bool = True) -> Dict[str, Any]:
        text = str(content or "").strip()
        if len(text) < 3:
            return {"ok": False, "error": "content too short"}
        if len(text) > MAX_TEXT:
            return {"ok": False, "error": "content too large"}
        s = _load()
        if len(s["notes"]) >= MAX_NOTES:
            return {"ok": False, "error": "note cap reached"}
        nid = "n%08x" % int(s["next_seq"])
        s["next_seq"] += 1
        kw = _keywords(text)
        tagset = list(dict.fromkeys(
            [str(t).strip().casefold() for t in (tags or []) if str(t).strip()]))
        tagset = [t for t in tagset if t][:10]
        note = Note(id=nid, content=text, tags=tagset, keywords=kw,
                    context="", category=str(category or "general")[:60],
                    timestamp=_normal_timestamp(timestamp))
        toks = _tokens(text)
        # 1) find related notes -> create links
        related: List[tuple] = []
        for mid, other in s["notes"].items():
            sim = _jaccard(toks, other.get("keywords", [])) + _jaccard(
                toks, _tokens(other.get("content", "")))
            if sim > 0.18:
                related.append((sim, mid))
        related.sort(reverse=True)
        picked = related[:MAX_LINKS_PER_NOTE]
        note.links = [mid for _, mid in picked]
        note.context = ("Related notes: " + ", ".join(mid for _, mid in picked[:4])
                        if picked else "No related notes yet.")
        data = note.to_dict()
        data["tokens"] = toks  # retrieval math (Cognee/LangMem) uses this field
        s["notes"][nid] = data
        for _, mid in picked:
            s["links"].append({"src": nid, "dst": mid,
                               "ts": time.time(), "reason": "semantic-overlap"})
        # 2) evolution: enrich neighbours' context + tags
        evolved = 0
        if evolve:
            for _, mid in picked:
                other = s["notes"].get(mid)
                if not other:
                    continue
                ctx = str(other.get("context", ""))
                addition = "linked to " + nid
                if addition not in ctx:
                    other["context"] = (ctx + " | " + addition)[:2000]
                merged = list(dict.fromkeys(other.get("tags", []) + kw[:2]))[:12]
                other["tags"] = merged
                other.setdefault("links", [])
                if nid not in other["links"]:
                    other["links"].append(nid)
                    s["links"].append({"src": mid, "dst": nid,
                                       "ts": time.time(), "reason": "evolution"})
                other["updated"] = time.time()
                evolved += 1
        _save(s)
        _audit("add_note", {"id": nid, "tags": tagset, "links": len(picked),
                            "evolved": evolved})
        return {"ok": True, "id": nid, "keywords": kw, "tags": tagset,
                "links": note.links, "evolved": evolved}

    def read(self, mid: str) -> Dict[str, Any]:
        return dict(_load()["notes"].get(str(mid), {}))

    def search_agentic(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Hybrid retrieval with one-hop link expansion (Zettelkasten walk)."""
        from brain.langmem_memory import _score_rows
        s = _load()
        rows = list(s["notes"].values())
        if not rows:
            return []
        scored = _score_rows(query, rows)[:max(1, min(int(k) * 2, 100))]
        qtok = set(_tokens(query))
        out, seen = [], set()
        for r in scored:
            if r["id"] in seen:
                continue
            seen.add(r["id"])
            boost = 0.0
            for link in r.get("links", []):
                nb = s["notes"].get(link)
                if nb and qtok & set(nb.get("keywords", [])):
                    boost += 0.05
            out.append({**r, "score": round(min(1.0, r["score"] + boost), 4)})
            if len(out) >= max(1, min(int(k), 50)):
                break
        return out

    def update(self, mid: str, content: str = "",
               tags: Optional[Iterable[str]] = None) -> Dict[str, Any]:
        s = _load()
        note = s["notes"].get(str(mid))
        if not note:
            return {"ok": False, "error": "unknown note id"}
        if content:
            note["content"] = str(content).strip()
            note["keywords"] = _keywords(note["content"])
            note["tokens"] = _tokens(note["content"])
        if tags is not None:
            note["tags"] = list(dict.fromkeys(str(t).strip().casefold()
                                              for t in tags if str(t).strip()))[:10]
        note["updated"] = time.time()
        _save(s)
        _audit("update", {"id": mid})
        return {"ok": True, "id": mid, "op": "update"}

    def delete(self, mid: str, confirm: str = "") -> Dict[str, Any]:
        s = _load()
        if str(mid) not in s["notes"]:
            return {"ok": False, "error": "unknown note id"}
        if str(confirm).casefold() not in ("yes", "confirm", "haan"):
            return {"ok": False, "dry_run": True, "id": mid,
                    "hint": 'confirm="yes" se delete karein'}
        s["notes"].pop(str(mid), None)
        s["links"] = [l for l in s["links"]
                      if l.get("src") != mid and l.get("dst") != mid]
        for note in s["notes"].values():
            note["links"] = [x for x in note.get("links", []) if x != mid]
        _save(s)
        _audit("delete", {"id": mid}, "note removed")
        return {"ok": True, "id": mid, "deleted": True}

    def evolve(self, mid: str = "") -> Dict[str, Any]:
        """Explicit evolution pass: refresh tags/keywords of links for a note
        or the whole network."""
        s = _load()
        if mid and str(mid) not in s["notes"]:
            return {"ok": False, "error": "unknown note id"}
        targets = [str(mid)] if mid else list(s["notes"])
        changed = 0
        for nid in targets:
            note = s["notes"].get(nid)
            if not note:
                continue
            kw = _keywords(note.get("content", ""))
            note["keywords"] = kw
            neighbours = [s["notes"][l] for l in note.get("links", [])
                          if l in s["notes"]]
            extra = [w for nb in neighbours for w in nb.get("keywords", [])[:3]]
            note["tags"] = list(dict.fromkeys(note.get("tags", []) + extra))[:12]
            if not note.get("context") and neighbours:
                note["context"] = "evolved from " + ", ".join(
                    nb["id"] for nb in neighbours[:4])
            note["updated"] = time.time()
            changed += 1
        _save(s)
        _audit("evolve", {"targets": len(targets), "changed": changed})
        return {"ok": True, "changed": changed}

    def links(self, mid: str = "") -> List[Dict[str, Any]]:
        s = _load()
        if mid:
            return [l for l in s["links"]
                    if l.get("src") == mid or l.get("dst") == mid]
        return s["links"]

    def graph(self, limit: int = 100) -> Dict[str, Any]:
        s = _load()
        return {"nodes": [{"id": n["id"], "tags": n.get("tags", []),
                           "links": n.get("links", [])}
                          for n in list(s["notes"].values())[:limit]],
                "edges": s["links"][:limit]}

    def stats(self) -> Dict[str, Any]:
        s = _load()
        return {"version": VERSION, "license": LICENSE, "source": SOURCE,
                "notes": len(s["notes"]), "links": len(s["links"]),
                "categories": sorted({n.get("category", "general")
                                      for n in s["notes"].values()}),
                "state": str(state_path())}


def check_view() -> str:
    g = AgenticMemorySystem().stats()
    return (f"🧠 A-MEM {VERSION} [{LICENSE}]\n"
            f"   notes={g['notes']} links={g['links']} "
            f"categories={g['categories']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def tool_amem(op: str = "check", text: str = "", tags: str = "",
              category: str = "general", timestamp: str = "", k: int = 5,
              note_id: str = "", confirm: str = "") -> str:
    """Registry tool `amem` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        sysm = AgenticMemorySystem()
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(sysm.stats(), indent=2, ensure_ascii=False)
        if o in ("add", "add_note"):
            tag_list = [t.strip() for t in str(tags or "").split(",") if t.strip()]
            r = sysm.add_note(text, tag_list, category, timestamp)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "read":
            r = sysm.read(note_id)
            return json.dumps(r, indent=2, ensure_ascii=False) if r else "❌ unknown note id"
        if o in ("search", "search_agentic"):
            rows = sysm.search_agentic(text or tags, k)
            if not rows:
                return "🧠 amem search: koi match nahi"
            return "\n".join(f"  • [{r['id']}|{r['score']}|{r.get('tags')}] "
                             f"{r['content'][:140]}" for r in rows)
        if o == "update":
            r = sysm.update(note_id, text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "evolve":
            return "✅ " + json.dumps(sysm.evolve(note_id), ensure_ascii=False)
        if o == "links":
            return json.dumps(sysm.links(note_id), indent=2, ensure_ascii=False)
        if o == "graph":
            return json.dumps(sysm.graph(k), indent=2, ensure_ascii=False)[:12000]
        if o in ("forget", "delete"):
            return json.dumps(sysm.delete(note_id, confirm), indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(k)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ amem %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_amem_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "amem":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_amem("stats")
    if sub == "add":
        return tool_amem("add", text=rest, tags=extra, category=more or "general")
    if sub == "read":
        return tool_amem("read", note_id=rest)
    if sub == "search":
        return tool_amem("search", text=rest,
                         k=int(extra) if extra.isdigit() else 5)
    if sub == "update":
        return tool_amem("update", note_id=rest, text=extra)
    if sub == "evolve":
        return tool_amem("evolve", note_id=rest)
    if sub == "links":
        return tool_amem("links", note_id=rest)
    if sub == "graph":
        return tool_amem("graph", k=int(rest) if rest.isdigit() else 100)
    if sub == "forget":
        return tool_amem("forget", note_id=rest,
                         confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "audit":
        return tool_amem("audit", k=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
