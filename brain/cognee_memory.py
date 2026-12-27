"""Cognee Memory Layer v1.0 — brain/cognee_memory.py

Feature adopted: topoteretes/cognee (**Apache-2.0**, LICENSE verbatim +
ORIGIN.md in `external/cognee/`). Cognee = open-source AI memory platform:
documents/code/conversations -> persistent knowledge graph -> hybrid recall.

House port (stdlib-only, offline, zero network). Cognee ka poora server stack
(Postgres + vector DB + GLiNER models) nahi laya — uski **core semantics**
layi hain, existing OKTIMAS conventions ke sath:

  * remember(text, dataset, session)  -> chunks + entities + relations
  * recall(query, datasets, strategy) -> hybrid: BM25 + TF-IDF cosine + graph
  * improve(feedback, session)        -> feedback scoring + session distill
  * forget(item/dataset)              -> dry-run + explicit confirm
  * code_graph(path/text)             -> Python symbols -> code knowledge graph
  * graph_export / graph_stats        -> inspectable evidence
  * context(query)                    -> ready-to-inject agent context

Sab kuch local (`brain/data/cognee_state.json`, env override), redacted audit
(super_guard.AuditLog reuse). Koi network call nahi, koi API key nahi.

Commands (`cognee ...` — master_brain route + registry tool `cognee`):
    cognee check | stats | datasets | graph [limit] | export
    cognee remember <text> [dataset] | code <path-or-text>
    cognee recall <query> [limit] | context <query>
    cognee feedback <item-id> <score> | session start|end <id> | distill
    cognee forget item <id> (confirm=yes) | forget dataset <name> (confirm=yes)
    cognee audit [n]
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/topoteretes/cognee"
LICENSE = "Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "cognee_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "cognee_audit.jsonl"

MAX_TEXT = 200_000
MAX_ITEMS = 5_000
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120

_USAGE = ("cognee: check | stats | datasets | graph | export | remember "
          "<text> [ds] | code <text> | recall <query> [limit] | context "
          "<query> | feedback <id> <score> | session start|end <id> | "
          "distill | forget item|dataset <value> confirm=yes | audit")

_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "to", "of",
    "in", "on", "at", "by", "for", "and", "or", "but", "with", "as", "it",
    "its", "this", "that", "these", "those", "from", "into", "about", "over",
    "after", "before", "than", "then", "so", "if", "not", "no", "do", "does",
    "did", "have", "has", "had", "he", "she", "they", "them", "his", "her",
    "their", "we", "you", "i", "me", "my", "our", "your", "will", "would",
    "can", "could", "should", "may", "might", "must", "ye", "aur", "ka",
    "ki", "ke", "hai", "hain", "tha", "thi", "the", "se", "par", "men",
    "ko", "ka", "ek", "woh", "yeh", "nahin", "nahi",
}

# Cognee-style relation cue phrases (deterministic, no LLM).
_REL_PATTERNS = [
    (re.compile(r"\b(\w[\w\- ]{0,40}?)\s+(?:was\s+)?born\s+in\s+(\w[\w\- ]{0,40})", re.I), "born_in"),
    (re.compile(r"\b(\w[\w\- ]{0,40}?)\s+(?:works?|worked|working)\s+(?:at|for|in)\s+(\w[\w\- ]{0,40})", re.I), "works_at"),
    (re.compile(r"\b(\w[\w\- ]{0,40}?)\s+(?:is|was)\s+(?:a|an|the)\s+(\w[\w\- ]{0,40})", re.I), "is_a"),
    (re.compile(r"\b(\w[\w\- ]{0,40}?)\s+(?:created|built|made|wrote|founded)\s+(\w[\w\- ]{0,40})", re.I), "created"),
    (re.compile(r"\b(\w[\w\- ]{0,40}?)\s+(?:likes?|prefers?|uses?)\s+(\w[\w\- ]{0,40})", re.I), "prefers"),
]


# ─────────────────────────────────────────────────────────────────────────────
# paths / state
# ─────────────────────────────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_COGNEE_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_COGNEE_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {
        "version": VERSION,
        "next_id": 1,
        "datasets": {},
        "items": {},
        "entities": {},
        "relations": [],
        "sessions": {},
        "feedback": [],
    }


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


def _audit(op: str, args: Dict[str, Any], decision: str = "ok",
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="cognee", arguments=args, decision=decision,
            status="ok", risk="low", detail=detail)
    except Exception:
        pass  # audit must never break the memory layer


def _slug(name: str, default: str = "default") -> str:
    v = re.sub(r"[^\w\-]+", "_", str(name or "").strip().casefold()).strip("_")
    if not v or v in ("..", ".") or ".." in v:
        return default
    return v[:64]


def _tokens(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-z0-9_]+", str(text or "").casefold())
            if len(w) > 2 and w not in _STOP]


def _chunks(text: str) -> List[str]:
    text = str(text or "").strip()
    if not text:
        return []
    out, start, n = [], 0, len(text)
    while start < n:
        end = min(start + CHUNK_SIZE, n)
        if end < n:
            cut = max(text.rfind(". ", start, end),
                      text.rfind("\n", start, end))
            if cut > start + CHUNK_SIZE // 2:
                end = cut + 1
        out.append(text[start:end].strip())
        if end >= n:
            break
        start = max(end - CHUNK_OVERLAP, start + 1)
    return [c for c in out if c]


_VERB_STOP = {"worked", "works", "working", "born", "created", "made",
              "wrote", "founded", "likes", "prefers", "uses", "was", "is",
              "were", "the", "at", "for", "in", "she", "he", "they", "it"}


def _clean_np(raw: str) -> str:
    """Trim a regex noun-phrase to <=3 clean words (no cue verbs/stops)."""
    words = re.findall(r"[A-Za-z][\w\-]*", str(raw or ""))
    out: List[str] = []
    for w in words:
        lw = w.casefold()
        if lw in _STOP or lw in _VERB_STOP:
            if out:
                break
            continue
        out.append(w)
        if len(out) >= 3:
            break
    return " ".join(out)


def _extract_entities(text: str) -> Tuple[List[Tuple[str, str]],
                                           List[Tuple[str, str, str]]]:
    """Deterministic entity + relation extraction (no model download)."""
    ents: List[Tuple[str, str]] = []
    # Capitalised multi-word mentions (Roman-Urdu / English both fine).
    for m in re.finditer(r"\b([A-Z][\w]+(?:\s+[A-Z][\w]+){0,3})\b", text):
        name = _clean_np(m.group(1))
        if name and name.casefold() not in _VERB_STOP:
            ents.append((name, "entity"))
    # Cue-phrase relations -> both endpoints become entities + a relation.
    rels: List[Tuple[str, str, str]] = []
    for rx, label in _REL_PATTERNS:
        for m in rx.finditer(text):
            src = _clean_np(m.group(1))
            dst = _clean_np(m.group(2))
            if src and dst and src.casefold() != dst.casefold():
                rels.append((src, dst, label))
                ents.append((src, "entity"))
                ents.append((dst, "entity"))
    # de-dup, stable order
    seen, out = set(), []
    for e in ents:
        k = e[0].casefold()
        if k not in seen:
            seen.add(k)
            out.append(e)
    return out, rels


def _cosine(a: Counter, b: Counter, idf: Dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    num = 0.0
    na = nb = 0.0
    for w, av in a.items():
        weight = idf.get(w, 1.0)
        na += (av * weight) ** 2
        if w in b:
            num += av * b[w] * weight * weight
    for w, bv in b.items():
        weight = idf.get(w, 1.0)
        nb += (bv * weight) ** 2
    den = math.sqrt(na) * math.sqrt(nb)
    return num / den if den else 0.0


def _bm25(query_counts: Counter, doc_counts: Counter, idf: Dict[str, float],
          doc_len: int, avg_len: float, k1: float = 1.5,
          b: float = 0.75) -> float:
    score = 0.0
    for w, qf in query_counts.items():
        f = doc_counts.get(w, 0)
        if not f:
            continue
        denom = f + k1 * (1 - b + b * (doc_len / avg_len if avg_len else 1))
        score += idf.get(w, 1.0) * f * (k1 + 1) / denom * qf
    return score


def _graph_score(query_tokens: List[str], item: Dict[str, Any],
                 s: Dict[str, Any]) -> float:
    hits = 0
    for e in item.get("entities", []):
        if any(t in str(e).casefold() for t in query_tokens):
            hits += 1
    # one-hop expansion: query entity -> neighbour edges on this item
    ents = {str(e).casefold() for e in item.get("entities", [])}
    for r in s.get("relations", []):
        if (str(r.get("src", "")).casefold() in ents or
                str(r.get("dst", "")).casefold() in ents):
            if any(t in (str(r.get("src", "")) + " " + str(r.get("dst", "")) +
                         " " + str(r.get("rel", ""))).casefold()
                   for t in query_tokens):
                hits += 0.5
    return min(hits / 3.0, 1.0)


# ─────────────────────────────────────────────────────────────────────────────
# core operations (Cognee API names)
# ─────────────────────────────────────────────────────────────────────────────
def remember(text: str, dataset: str = "default", session: str = "",
             source: str = "text") -> Dict[str, Any]:
    """Store content into durable graph memory (Cognee `remember`)."""
    text = str(text or "").strip()
    if not text:
        return {"ok": False, "error": "empty text"}
    if len(text) > MAX_TEXT:
        return {"ok": False, "error": f"text too large (>{MAX_TEXT})"}
    s = _load()
    if len(s["items"]) >= MAX_ITEMS:
        return {"ok": False, "error": f"item cap reached ({MAX_ITEMS})"}
    ds = _slug(dataset)
    parts = _chunks(text)
    ents, rels = _extract_entities(text)
    ids: List[str] = []
    for part in parts:
        iid = "c%08x" % int(s["next_id"])
        s["next_id"] += 1
        item = {
            "id": iid, "text": part, "dataset": ds, "session": _slug(session, "") if session else "",
            "source": source, "ts": time.time(),
            "entities": [e[0] for e in ents], "tokens": _tokens(part),
            "feedback": 0,
        }
        s["items"][iid] = item
        ids.append(iid)
    d = s["datasets"].setdefault(ds, {"created": time.time(), "items": []})
    d["items"].extend(ids)
    for name, etype in ents:
        e = s["entities"].setdefault(name, {"type": etype, "mentions": [], "created": time.time()})
        e["mentions"] = list(dict.fromkeys(e["mentions"] + ids))[:200]
    for src, dst, label in rels:
        s["relations"].append({"src": src, "rel": label, "dst": dst,
                               "evidence": ids[0] if ids else "", "ts": time.time()})
    if len(s["relations"]) > 20_000:
        s["relations"] = s["relations"][-20_000:]
    if session:
        sid = _slug(session, "")
        ss = s["sessions"].setdefault(sid, {"start": time.time(), "end": None,
                                            "items": [], "lessons": []})
        ss["items"].extend(ids)
    _save(s)
    _audit("remember", {"dataset": ds, "chunks": len(ids), "entities": len(ents),
                        "relations": len(rels)}, detail="cognee remember")
    return {"ok": True, "dataset": ds, "chunks": len(ids), "ids": ids,
            "entities": len(ents), "relations": len(rels), "session": session}


def ingest_code(source: str, path: str = "") -> Dict[str, Any]:
    """Python source -> symbol graph (functions/classes/imports)."""
    src = str(source or "")
    if not src and path:
        try:
            p = Path(path)
            if not p.exists() or p.stat().st_size > MAX_TEXT:
                return {"ok": False, "error": "bad path or file too large"}
            src = p.read_text(encoding="utf-8", errors="ignore")
        except Exception as exc:
            return {"ok": False, "error": str(exc)[:120]}
    if not src.strip():
        return {"ok": False, "error": "empty source"}
    symbols: List[Tuple[str, str]] = []
    for m in re.finditer(r"^\s*(?:async\s+)?def\s+(\w+)|^\s*class\s+(\w+)", src, re.M):
        symbols.append(((m.group(1) or m.group(2)), "function" if m.group(1) else "class"))
    imports = re.findall(r"^\s*(?:from\s+([\w.]+)\s+import\s+\w+|import\s+([\w.]+))", src, re.M)
    mods = [a or b for a, b in imports]
    lines = [f"SOURCE {path}".strip()]
    for name, kind in symbols:
        lines.append(f"{kind.capitalize()} {name}")
    for mod in mods[:50]:
        lines.append(f"imports {mod}")
    res = remember("\n".join(lines), dataset="code", session="", source="code")
    res["symbols"] = len(symbols)
    res["imports"] = len(mods)
    return res


def recall(query: str, datasets: Optional[Iterable[str]] = None,
           strategy: str = "hybrid", limit: int = 5) -> List[Dict[str, Any]]:
    """Hybrid retrieval: BM25 + TF-IDF cosine + graph score (Cognee `recall`)."""
    q = str(query or "").strip()
    if not q:
        return []
    s = _load()
    wanted = {_slug(d) for d in datasets} if datasets else None
    items = [it for it in s["items"].values()
             if not wanted or it.get("dataset") in wanted]
    if not items:
        return []
    qt = _tokens(q)
    qc = Counter(qt)
    df: Counter = Counter()
    for it in items:
        df.update(set(it.get("tokens", [])))
    N = len(items) + 1
    idf = {w: math.log((N - df[w] + 0.5) / (df[w] + 0.5) + 1.0)
           for w in set(qt) | {w for it in items for w in it.get("tokens", [])}}
    lens = [len(it.get("tokens", [])) for it in items]
    avg = sum(lens) / len(lens) if lens else 1.0
    mode = strategy.casefold()
    scored: List[Tuple[float, Dict[str, Any]]] = []
    for it in items:
        counts = Counter(it.get("tokens", []))
        bm = _bm25(qc, counts, idf, len(counts), avg)
        cs = _cosine(qc, counts, idf)
        gr = _graph_score(qt, it, s)
        if mode == "bm25":
            score = bm
        elif mode == "vector":
            score = cs
        elif mode == "graph":
            score = gr
        else:
            score = 0.35 * min(bm, 5) / 5 + 0.35 * cs + 0.30 * gr
        if score > 0:
            scored.append((score, it))
    scored.sort(key=lambda x: -x[0])
    out = []
    for score, it in scored[:max(1, min(int(limit), 50))]:
        out.append({
            "id": it["id"], "text": it["text"], "dataset": it.get("dataset", ""),
            "session": it.get("session", ""), "source": it.get("source", "text"),
            "score": round(score, 4), "entities": it.get("entities", [])[:10],
            "ts": it.get("ts", 0),
        })
    return out


def recall_json(query: str, datasets: Optional[Iterable[str]] = None,
                strategy: str = "hybrid", limit: int = 5) -> str:
    return json.dumps({"query": query, "strategy": strategy,
                       "results": recall(query, datasets, strategy, limit)},
                      indent=2, ensure_ascii=False)


def context(query: str, limit: int = 4) -> str:
    rows = recall(query, limit=limit)
    if not rows:
        return ""
    lines = ["COGNEE MEMORY CONTEXT:"]
    for r in rows:
        lines.append(f"  [{r['id']} | {r['dataset']} | {r['score']}] "
                     f"{r['text'][:240]}")
    return "\n".join(lines)


def improve(feedback: str = "", item_id: str = "", score: float = 1.0,
            session: str = "") -> Dict[str, Any]:
    """Apply feedback / promote session lessons into permanent memory."""
    s = _load()
    # 1) free-text feedback -> record + queue as a session lesson (auto-create)
    if feedback:
        fb = str(feedback).strip()
        if len(fb) < 3:
            return {"ok": False, "error": "feedback too short"}
        s["feedback"].append({"item": item_id or "", "text": fb[:2000],
                              "score": float(score) if isinstance(score, (int, float)) else 1.0,
                              "ts": time.time()})
        sid = _slug(session, "active") or "active"
        s["sessions"].setdefault(sid, {"start": time.time(), "end": None,
                                       "items": [], "lessons": []})["lessons"].append(fb[:500])
        _save(s)
        return {"ok": True, "feedback": len(s["feedback"]), "session": sid}
    # 2) scored feedback on a specific stored item
    if item_id:
        it = s["items"].get(item_id)
        if not it:
            return {"ok": False, "error": "unknown item id"}
        try:
            val = float(score)
        except (TypeError, ValueError):
            val = 1.0
        it["feedback"] = max(-10.0, min(10.0, val))
        s["feedback"].append({"item": item_id, "score": val, "ts": time.time()})
        _save(s)
        return {"ok": True, "item": item_id, "feedback": it["feedback"]}
    # 3) session end -> promote queued lessons into permanent memory
    if session:
        sid = _slug(session, "")
        ss = s["sessions"].get(sid)
        if not ss:
            return {"ok": False, "error": "unknown session"}
        lessons = ss.get("lessons", [])
        r = remember("\n".join(lessons), dataset="lessons", session="",
                     source="distill") if lessons else None
        # remember() saved its own state — reload before mutating the session
        s = _load()
        s["sessions"].get(sid, {})["end"] = time.time()
        _save(s)
        return {"ok": True, "session": sid, "lessons": len(lessons),
                "promoted": bool(r and r.get("ok"))}
    return {"ok": False, "error": "item_id | feedback | session required"}


def session_start(sid: str = "") -> Dict[str, Any]:
    s = _load()
    sid = _slug(sid, "s%d" % int(time.time()))
    s["sessions"].setdefault(sid, {"start": time.time(), "end": None,
                                   "items": [], "lessons": []})
    _save(s)
    return {"ok": True, "session": sid}


def session_end(sid: str = "") -> Dict[str, Any]:
    return improve(session=sid)


def forget(item_id: str = "", dataset: str = "", confirm: str = "") -> Dict[str, Any]:
    """Dry-run by default; destructive delete only with confirm=yes."""
    s = _load()
    target = ""
    if item_id:
        if item_id not in s["items"]:
            return {"ok": False, "error": "unknown item id"}
        target = "item:" + item_id
        count = 1
    elif dataset:
        ds = _slug(dataset)
        ids = s["datasets"].get(ds, {}).get("items", [])
        target = "dataset:" + ds
        count = len(ids)
    else:
        return {"ok": False, "error": "item_id or dataset required"}
    if str(confirm).strip().casefold() not in ("yes", "confirm", "haan"):
        return {"ok": False, "dry_run": True, "target": target,
                "would_delete": count,
                "hint": 'confirm="yes" se delete karein'}
    if item_id:
        it = s["items"].pop(item_id, None)
        if it:
            ds = it.get("dataset", "default")
            s["datasets"].get(ds, {}).setdefault("items", [])
            s["datasets"][ds]["items"] = [i for i in s["datasets"][ds]["items"] if i != item_id]
            for e in s["entities"].values():
                e["mentions"] = [i for i in e.get("mentions", []) if i != item_id]
            s["relations"] = [r for r in s["relations"] if r.get("evidence") != item_id]
    else:
        ds = _slug(dataset)
        ids = list(s["datasets"].get(ds, {}).get("items", []))
        for i in ids:
            s["items"].pop(i, None)
        s["datasets"].pop(ds, None)
        s["relations"] = [r for r in s["relations"] if r.get("evidence") not in ids]
        for e in s["entities"].values():
            e["mentions"] = [i for i in e.get("mentions", []) if i not in ids]
    _save(s)
    _audit("forget", {"target": target, "deleted": count}, "ok",
           "cognee forget confirmed")
    return {"ok": True, "target": target, "deleted": count}


def graph_stats() -> Dict[str, Any]:
    s = _load()
    return {
        "version": VERSION, "license": LICENSE, "source": SOURCE,
        "items": len(s["items"]), "datasets": len(s["datasets"]),
        "entities": len(s["entities"]), "relations": len(s["relations"]),
        "sessions": len(s["sessions"]), "feedback": len(s["feedback"]),
        "state": str(state_path()),
    }


def graph_export(limit: int = 200) -> Dict[str, Any]:
    s = _load()
    return {
        "nodes": [{"id": k, **v} for k, v in list(s["entities"].items())[:limit]],
        "edges": s["relations"][:limit],
        "datasets": list(s["datasets"].keys()),
    }


def audit_tail(n: int = 20) -> List[str]:
    try:
        rows = audit_path().read_text(encoding="utf-8").splitlines()
        return rows[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def check_view() -> str:
    g = graph_stats()
    return (f"🧠 COGNEE MEMORY {VERSION} [{LICENSE}]\n"
            f"   items={g['items']} datasets={g['datasets']} "
            f"entities={g['entities']} relations={g['relations']}\n"
            f"   sessions={g['sessions']} feedback={g['feedback']}\n"
            f"   state={g['state']}\n"
            f"   {_USAGE}")


# ─────────────────────────────────────────────────────────────────────────────
# tool bridge + command dispatcher
# ─────────────────────────────────────────────────────────────────────────────
def tool_cognee(op: str = "check", text: str = "", dataset: str = "default",
                query: str = "", limit: int = 5, strategy: str = "hybrid",
                item_id: str = "", score: float = 1.0, session: str = "",
                confirm: str = "", path: str = "", source: str = "") -> str:
    """Registry tool `cognee` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(graph_stats(), indent=2, ensure_ascii=False)
        if o == "datasets":
            s = _load()
            return json.dumps({k: {"items": len(v.get("items", [])),
                                   "created": v.get("created")}
                               for k, v in s["datasets"].items()},
                              indent=2, ensure_ascii=False)
        if o == "remember":
            r = remember(text, dataset, session, source)
            return (f"✅ remembered {r.get('chunks', 0)} chunks into "
                    f"'{r.get('dataset')}' — {r.get('entities', 0)} entities, "
                    f"{r.get('relations', 0)} relations" if r.get("ok")
                    else "❌ " + str(r.get("error")))
        if o == "code":
            r = ingest_code(text or source, path)
            return (f"✅ code graph: {r.get('symbols', 0)} symbols, "
                    f"{r.get('imports', 0)} imports" if r.get("ok")
                    else "❌ " + str(r.get("error")))
        if o == "recall":
            rows = recall(query or text, [dataset] if dataset != "default" else None,
                          strategy, limit)
            if not rows:
                return "🧠 recall: koi match nahi"
            lines = [f"🧠 RECALL [{strategy}] — {len(rows)} hits"]
            for r in rows:
                lines.append(f"  • [{r['id']}|{r['dataset']}|{r['score']}] "
                             f"{r['text'][:140]}")
            return "\n".join(lines)
        if o == "recall_json":
            return recall_json(query or text, None, strategy, limit)
        if o == "context":
            return context(query or text, limit) or "🧠 context: kuch nahi mila"
        if o == "graph":
            g = graph_export(limit)
            return json.dumps(g, indent=2, ensure_ascii=False)[:6000]
        if o == "export":
            return json.dumps(graph_export(500), indent=2, ensure_ascii=False)[:12000]
        if o == "feedback":
            r = improve(feedback=text, item_id=item_id, score=score, session=session)
            return "✅ " + json.dumps(r, ensure_ascii=False) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "session":
            sub = str(session or text or "start").casefold()
            if sub in ("start", "new"):
                return "✅ " + json.dumps(session_start(item_id or ""), ensure_ascii=False)
            return "✅ " + json.dumps(session_end(session or item_id), ensure_ascii=False)
        if o == "distill":
            r = improve(session=session)
            return "✅ " + json.dumps(r, ensure_ascii=False) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "forget":
            r = forget(item_id=item_id, dataset=dataset, confirm=confirm)
            return json.dumps(r, indent=2, ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ cognee %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_cognee_command(text: str, raw: str = ""):
    """`cognee ...` dispatcher — None agar prefix match na ho."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() != "cognee":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_cognee("stats")
    if sub == "datasets":
        return tool_cognee("datasets")
    if sub == "graph":
        return tool_cognee("graph", limit=int(rest) if rest.isdigit() else 50)
    if sub == "export":
        return tool_cognee("export")
    if sub == "remember":
        return tool_cognee("remember", text=rest, dataset=extra or "default")
    if sub == "code":
        p = rest or extra
        if p and Path(p).exists():
            return tool_cognee("code", path=p)
        return tool_cognee("code", text=rest + (" " + extra if extra else ""))
    if sub == "recall":
        return tool_cognee("recall", query=rest,
                           limit=int(extra) if extra.isdigit() else 5)
    if sub == "context":
        return tool_cognee("context", query=rest)
    if sub == "feedback":
        bits = rest.split()
        if len(bits) >= 2:
            try:
                score = float(bits[-1])
                return tool_cognee("feedback", item_id=bits[0], score=score)
            except ValueError:
                pass
        return "❌ cognee feedback <item-id> <score>"
    if sub == "session":
        action = rest.casefold() or "start"
        return tool_cognee("session", session=action, item_id=extra)
    if sub == "distill":
        return tool_cognee("distill", session=rest)
    if sub == "forget":
        kind = rest.casefold() or "item"
        val = extra
        return tool_cognee("forget", item_id=val if kind == "item" else "",
                           dataset=val if kind == "dataset" else "",
                           confirm=os.environ.get("OKTIMAS_CONFIRM", ""))
    if sub == "audit":
        return tool_cognee("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
