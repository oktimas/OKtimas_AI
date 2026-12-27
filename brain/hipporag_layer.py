"""HippoRAG Layer v1.0 — brain/hipporag_layer.py

Feature adopted: OSU-NLP-Group/HippoRAG (**MIT**, verbatim LICENSE + ORIGIN.md
in `external/hipporag/`). HippoRAG 2 = "From RAG to Memory": OpenIE-style
triples build a knowledge graph, and retrieval runs Personalized PageRank
over that graph so multi-hop / associative questions find passages that
plain lexical search misses.

Native house port (stdlib-only, offline, deterministic — no PyTorch, no
OpenAI key, no downloaded weights):

  * index(docs)        — dedupe by normalized text, rule-based OpenIE triples,
                         entity↔passage + entity↔entity weighted graph
  * retrieve(query)    — Personalized PageRank seeded from query entities,
                         blended with a small lexical score (hippocampal
                         index + lexical safety net)
  * rag_qa(query)      — deterministic extractive answer over top passages
  * entities/triples/graph — inspect the learned index
  * index_manifest     — binds extraction + normalization + damping to state;
                         incompatible indexes are rejected, never silently mixed
  * delete/reset       — dry-run + explicit confirm
  * redacted audit     — reuses brain.super_guard.AuditLog

Commands (`hipporag ...`): check | stats | index <text> | retrieve <q> [k]
| qa <q> [k] | entities [k] | triples [k] | graph [k] | delete <id> [confirm=yes]
| audit [n] | verify | demo | reset confirm=yes
"""
from __future__ import annotations

import json
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/OSU-NLP-Group/HippoRAG"
LICENSE = "MIT"
MANIFEST = {
    "extraction": "openie-rules-v1",
    "normalization": "word-fold-v1",
    "damping": 0.85,
    "iterations": 40,
}

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "hipporag_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "hipporag_audit.jsonl"

MAX_TEXT = 100_000
MAX_PASSAGE = 20_000
MAX_DOCS = 5_000
MAX_ENTITIES = 20_000
MAX_TRIPLES = 100_000
MAX_K = 50

_USAGE = (
    "hipporag: check | stats | index <text> [--source=name] | "
    "retrieve <query> [k] | qa <query> [k] | entities [k] | triples [k] | "
    "graph [k] | delete <passage-id> [confirm=yes] | audit [n] | verify | "
    "demo | reset confirm=yes"
)

_STOP = {
    "the", "a", "an", "is", "are", "was", "were", "of", "to", "in", "for",
    "on", "and", "or", "with", "as", "by", "this", "that", "these", "those",
    "it", "its", "his", "her", "their", "from", "at", "be", "been", "being",
}

# Minimal rule-based OpenIE: (subject) (relation) (object). Deliberately narrow
# so results are stable across machines; upstream uses an LLM for this step.
_TRIPLE_RE = re.compile(
    r"\b([A-Za-z][A-Za-z0-9_'-]*(?:\s+[A-Za-z][A-Za-z0-9_'-]*){0,3})"
    r"\s+(is|was|are|were|works?\s+(?:at|with|on)|created|invented|founded|"
    r"likes?|prefers?|uses?|contains?|located\s+in|born\s+in|named|helps?|"
    r"connects?|relates?\s+to|studies?|teaches?|built|supports?)\s+"
    r"([A-Za-z][A-Za-z0-9_'-]*(?:\s+[A-Za-z][A-Za-z0-9_'-]*){0,4})\b",
    re.IGNORECASE,
)
_SENT_RE = re.compile(r"[.!?;\n]+")
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9_'-]{1,}")


class HippoRAGError(Exception):
    """Safe, user-presentable HippoRAG error."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_HIPPORAG_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_HIPPORAG_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {
        "version": VERSION,
        "manifest": dict(MANIFEST),
        "next_pid": 1,
        "display": {},
        "passages": {},
        "entities": {},
        "triples": [],
    }


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        return _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    manifest = s.get("manifest") or {}
    for k, v in MANIFEST.items():
        if manifest.get(k) != v:
            raise HippoRAGError(
                "manifest_mismatch",
                "Index identity does not match active configuration "
                f"({k}: {manifest.get(k)!r} != {v!r}). Re-index into a fresh "
                "save_dir instead of mixing incompatible state.",
            )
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
            tool="hipporag", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def is_available() -> bool:
    """Always True: the port is stdlib-only and needs no upstream package."""
    return True


def _tokens(text: str) -> List[str]:
    try:
        from brain.cognee_memory import _tokens as _tok
        base = [t for t in _tok(text or "") if len(t) > 1]
    except Exception:
        base = [m.group(0).lower() for m in _WORD_RE.finditer(text or "")]
    return [t for t in base if t not in _STOP]


def _norm(text: str) -> str:
    """Stable normalization key (word-fold-v1)."""
    return " ".join(_WORD_RE.findall(str(text or "").casefold()))


def _key(entity: str) -> str:
    return _norm(entity)[:120]


def _sentences(text: str) -> List[str]:
    return [x.strip() for x in _SENT_RE.split(text or "") if x.strip()]


def _extract_triples(text: str) -> List[Tuple[str, str, str]]:
    """Rule-based OpenIE triples + bounded in-passage co-occurrence edges."""
    triples: List[Tuple[str, str, str]] = []
    seen = set()
    for sent in _sentences(text):
        for match in _TRIPLE_RE.finditer(sent):
            s, r, o = (x.strip() for x in match.groups())
            if len(s) > 60 or len(o) > 60 or len(r) > 30:
                continue
            if not _key(s) or not _key(o) or _key(s) == _key(o):
                continue
            rk = " ".join(_norm(r).split())
            item = (_key(s), rk, _key(o))
            if item not in seen:
                seen.add(item)
                triples.append(item)
        # Co-occurrence: keeps unrelated-but-nearby concepts connected.
        words = _tokens(sent)
        uniq: List[str] = []
        for w in words:
            if w not in uniq:
                uniq.append(w)
        for i, a in enumerate(uniq[:5]):
            for b in uniq[i + 1:5]:
                item = (a, "co_occurs", b)
                if item not in seen:
                    seen.add(item)
                    triples.append(item)
    return triples[:200]


def _build_graph(s: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
    adj: Dict[str, Dict[str, float]] = defaultdict(dict)

    def add(a: str, b: str, w: float) -> None:
        if a == b:
            return
        adj[a][b] = adj[a].get(b, 0.0) + w
        adj[b][a] = adj[b].get(a, 0.0) + w

    for pid, p in s["passages"].items():
        pn = "p:" + str(pid)
        for entity, count in p.get("entities", {}).items():
            add(pn, "e:" + entity, 1.0 + min(int(count), 5) * 0.25)
    for tr in s["triples"]:
        add("e:" + tr["s"], "e:" + tr["o"], float(tr.get("weight", 1.0)))
    return dict(adj)


def _ppr(
    adj: Dict[str, Dict[str, float]],
    seed: Dict[str, float],
    damping: float,
    iterations: int,
) -> Dict[str, float]:
    """Personalized PageRank — the HippoRAG retrieval core."""
    total = sum(seed.values())
    if total <= 0:
        return {}
    base = {k: v / total for k, v in seed.items()}
    v: Dict[str, float] = dict(base)
    for node in adj:
        v.setdefault(node, 0.0)
    for _ in range(max(1, iterations)):
        incoming: Dict[str, float] = defaultdict(float)
        for u, nbrs in adj.items():
            vu = v.get(u, 0.0)
            if vu <= 0:
                continue
            z = sum(nbrs.values()) or 1.0
            for n, w in nbrs.items():
                incoming[n] += vu * (w / z)
        nxt: Dict[str, float] = {}
        for node in set(v) | set(incoming):
            nxt[node] = (1.0 - damping) * base.get(node, 0.0) + damping * incoming.get(node, 0.0)
        delta = sum(abs(nxt.get(k, 0.0) - v.get(k, 0.0)) for k in set(nxt) | set(v))
        v = nxt
        if delta < 1e-9:
            break
    return v


def check_view() -> str:
    try:
        s = _load()
        return (
            f"🧠 HIPPORAG LAYER v{VERSION} — {LICENSE} — passages="
            f"{len(s['passages'])} entities={len(s['entities'])} "
            f"triples={len(s['triples'])} (offline, stdlib-only)"
        )
    except HippoRAGError as exc:
        return f"❌ hipporag {exc.code}: {exc.message}"


def stats() -> Dict[str, Any]:
    s = _load()
    return {
        "name": "HippoRAG 2",
        "version": VERSION,
        "license": LICENSE,
        "source": SOURCE,
        "available": True,
        "offline": True,
        "passages": len(s["passages"]),
        "entities": len(s["entities"]),
        "triples": len(s["triples"]),
        "manifest": dict(s["manifest"]),
    }


def index(docs: Sequence[Any], source: str = "") -> Dict[str, Any]:
    """Index strings or `{"text","source","title"}` dicts. Dedupes by text."""
    if isinstance(docs, (str, bytes)) or not isinstance(docs, Sequence):
        raise HippoRAGError("invalid_docs", "docs must be a list of strings or objects.")
    if not docs:
        raise HippoRAGError("empty_docs", "No documents supplied.")
    if len(docs) > MAX_DOCS:
        raise HippoRAGError("too_many_docs", f"At most {MAX_DOCS} docs per call.")
    s = _load()
    if len(s["passages"]) + len(docs) > MAX_DOCS:
        raise HippoRAGError("index_full", f"Index is capped at {MAX_DOCS} passages.")

    existing = {p["norm"] for p in s["passages"].values()}
    added, skipped, triple_count = 0, 0, 0
    for doc in docs:
        if isinstance(doc, dict):
            text = str(doc.get("text") or doc.get("content") or "")
            src = str(doc.get("source") or doc.get("title") or source or "")
        else:
            text = str(doc or "")
            src = str(source or "")
        if not text.strip():
            skipped += 1
            continue
        if len(text) > MAX_PASSAGE:
            raise HippoRAGError("passage_too_large", f"Passage exceeds {MAX_PASSAGE} chars.")
        nk = _norm(text)
        if not nk or nk in existing:
            skipped += 1
            continue
        existing.add(nk)
        triples = _extract_triples(text)
        ent_counts: Dict[str, int] = defaultdict(int)
        for subj, _rel, obj in triples:
            ent_counts[subj] += 1
            ent_counts[obj] += 1
        for word in _tokens(text):
            if word in ent_counts:
                ent_counts[word] += 1
        if not ent_counts:
            for word in _tokens(text)[:8]:
                ent_counts[word] += 1
        if len(s["entities"]) + len(ent_counts) > MAX_ENTITIES:
            raise HippoRAGError("entity_cap", f"Index is capped at {MAX_ENTITIES} entities.")
        if len(s["triples"]) + len(triples) > MAX_TRIPLES:
            raise HippoRAGError("triple_cap", f"Index is capped at {MAX_TRIPLES} triples.")

        pid = "p%08d" % s["next_pid"]
        s["next_pid"] += 1
        s["passages"][pid] = {
            "id": pid,
            "text": text[:MAX_PASSAGE],
            "source": src,
            "norm": nk,
            "ts": time.time(),
            "entities": dict(ent_counts),
        }
        for ent, cnt in ent_counts.items():
            rec = s["entities"].setdefault(ent, {"count": 0, "pids": []})
            rec["count"] += cnt
            if pid not in rec["pids"]:
                rec["pids"].append(pid)
            s["display"].setdefault(ent, next(
                (w for w in _WORD_RE.findall(text) if _key(w) == ent), ent))
        for subj, rel, obj in triples:
            s["triples"].append({"s": subj, "r": rel, "o": obj, "pid": pid, "weight": 1.0})
        triple_count += len(triples)
        added += 1

    _save(s)
    _audit("index", {"docs": len(docs), "source": source[:80]},
           f"added={added} skipped={skipped} triples={triple_count}")
    return {"ok": True, "added": added, "skipped": skipped,
            "triples": triple_count, "passages": len(s["passages"])}


def retrieve(query: str, top_k: int = 5, mode: str = "ppr") -> List[Dict[str, Any]]:
    """PPR over the OpenIE graph, blended with a small lexical score."""
    if not isinstance(top_k, int) or not 1 <= top_k <= MAX_K:
        raise HippoRAGError("invalid_top_k", f"top_k must be 1..{MAX_K}.")
    if not str(query or "").strip():
        raise HippoRAGError("empty_query", "A query is required.")
    s = _load()
    if not s["passages"]:
        return []

    qtokens = _tokens(query)
    qset = set(qtokens)
    adj = _build_graph(s)
    seed: Dict[str, float] = {}
    for tok in qtokens:
        ent = _key(tok)
        if ent in s["entities"]:
            seed["e:" + ent] = seed.get("e:" + ent, 0.0) + 1.0
    scores = _ppr(adj, seed, float(MANIFEST["damping"]), int(MANIFEST["iterations"])) if seed else {}

    rows: List[Dict[str, Any]] = []
    for pid, p in s["passages"].items():
        pscore = scores.get("p:" + pid, 0.0)
        if mode == "lexical":
            pscore = 0.0
        ptoks = set(_tokens(p["text"]))
        lexical = (len(qset & ptoks) / len(qset)) if qset else 0.0
        total = pscore + 0.15 * lexical
        if total <= 0:
            continue
        rows.append({
            "id": pid,
            "score": round(total, 6),
            "ppr": round(pscore, 6),
            "lexical": round(lexical, 4),
            "text": p["text"],
            "source": p.get("source", ""),
            "why": "graph+ppr" if pscore else "lexical",
        })
    rows.sort(key=lambda r: (-r["score"], -r["ppr"], r["id"]))
    return rows[:top_k]


def rag_qa(query: str, top_k: int = 3) -> Dict[str, Any]:
    """Deterministic extractive QA — no model call, no key, no network."""
    rows = retrieve(query, top_k=top_k)
    if not rows:
        return {"ok": False, "answer": "❌ koi passage match nahi mila.", "sources": []}
    qset = set(_tokens(query))
    chunks: List[str] = []
    for row in rows:
        for sent in _sentences(row["text"]):
            if qset & set(_tokens(sent)):
                chunks.append(sent.strip())
        if len(chunks) >= 6:
            break
    answer = " ".join(chunks[:6])[:1200] or rows[0]["text"][:1200]
    _audit("qa", {"query": str(query)[:160], "top_k": top_k}, f"passages={len(rows)}")
    return {
        "ok": True,
        "answer": answer,
        "sources": [{"id": r["id"], "source": r["source"], "score": r["score"]} for r in rows],
    }


def entities(k: int = 20) -> List[Dict[str, Any]]:
    if not isinstance(k, int) or not 1 <= k <= MAX_K:
        raise HippoRAGError("invalid_k", f"k must be 1..{MAX_K}.")
    s = _load()
    rows = sorted(s["entities"].items(), key=lambda x: (-x[1]["count"], x[0]))
    return [{"entity": e, "display": s["display"].get(e, e),
             "count": v["count"], "passages": v["pids"]} for e, v in rows[:k]]


def triples(k: int = 20) -> List[Dict[str, str]]:
    if not isinstance(k, int) or not 1 <= k <= MAX_K:
        raise HippoRAGError("invalid_k", f"k must be 1..{MAX_K}.")
    s = _load()
    return [{"s": s["display"].get(t["s"], t["s"]), "r": t["r"],
             "o": s["display"].get(t["o"], t["o"]), "pid": t["pid"]}
            for t in s["triples"][-k:]]


def graph(k: int = 20) -> Dict[str, Any]:
    if not isinstance(k, int) or not 1 <= k <= MAX_K:
        raise HippoRAGError("invalid_k", f"k must be 1..{MAX_K}.")
    s = _load()
    adj = _build_graph(s)
    nodes = sorted(adj.items(), key=lambda x: (-len(x[1]), x[0]))[:k]
    return {
        "nodes": len(adj),
        "edges": sum(len(n) for n in adj.values()) // 2,
        "top": [{"node": n, "degree": len(nb),
                 "neighbours": sorted(nb, key=lambda z: (-nb[z], z))[:8]}
                for n, nb in nodes],
    }


def delete(passage_id: str = "", source: str = "", confirm: str = "") -> Dict[str, Any]:
    """Dry-run by default; confirm='yes' applies a cascade delete."""
    s = _load()
    targets = []
    if passage_id:
        if passage_id in s["passages"]:
            targets.append(passage_id)
    elif source:
        targets = [pid for pid, p in s["passages"].items() if p.get("source") == source]
    if not targets:
        return {"ok": False, "deleted": 0, "message": "Koi passage match nahi mila."}
    if str(confirm).strip().casefold() not in {"1", "true", "yes", "y"}:
        return {"ok": False, "dry_run": True, "matched": len(targets),
                "ids": targets[:20],
                "message": "Dry-run. Apply karne ke liye confirm=yes do."}
    for pid in targets:
        s["passages"].pop(pid, None)
    s["triples"] = [t for t in s["triples"] if t.get("pid") not in targets]
    live = set()
    for p in s["passages"].values():
        live.update(p.get("entities", {}))
    for ent in [e for e in s["entities"] if e not in live]:
        s["entities"].pop(ent, None)
        s["display"].pop(ent, None)
    _save(s)
    _audit("delete", {"ids": targets[:20], "confirm": "yes"}, f"deleted={len(targets)}")
    return {"ok": True, "deleted": len(targets), "entities": len(s["entities"])}


def reset(confirm: str = "") -> Dict[str, Any]:
    if str(confirm).strip().casefold() not in {"1", "true", "yes", "y"}:
        return {"ok": False, "dry_run": True,
                "message": "Dry-run. Index mitane ke liye confirm=yes do."}
    _save(_blank())
    _audit("reset", {"confirm": "yes"}, "index cleared")
    return {"ok": True, "passages": 0, "entities": 0, "triples": 0}


def audit(k: int = 20) -> List[Dict[str, Any]]:
    if not isinstance(k, int) or not 1 <= k <= 200:
        raise HippoRAGError("invalid_k", "k must be 1..200.")
    try:
        lines = audit_path().read_text(encoding="utf-8").splitlines()
    except Exception:
        return []
    out = []
    for line in lines[-k:]:
        try:
            out.append(json.loads(line))
        except Exception:
            continue
    return out


def verify() -> Dict[str, Any]:
    """Offline self-test on an isolated temp state; never touches live state."""
    import tempfile
    old = os.environ.get("OKTIMAS_HIPPORAG_STATE")
    old_audit = os.environ.get("OKTIMAS_HIPPORAG_AUDIT")
    tmp = tempfile.TemporaryDirectory()
    os.environ["OKTIMAS_HIPPORAG_STATE"] = str(Path(tmp.name) / "state.json")
    os.environ["OKTIMAS_HIPPORAG_AUDIT"] = str(Path(tmp.name) / "audit.jsonl")
    try:
        r = index(["Hassan studies neural networks. Neural networks help memory."],
                  source="verify")
        hits = retrieve("neural networks", top_k=2)
        return {
            "ok": bool(r["ok"] and hits),
            "indexed": r["added"],
            "retrieved": len(hits),
            "manifest": dict(MANIFEST),
            "stdlib_only": True,
        }
    finally:
        tmp.cleanup()
        if old is None:
            os.environ.pop("OKTIMAS_HIPPORAG_STATE", None)
        else:
            os.environ["OKTIMAS_HIPPORAG_STATE"] = old
        if old_audit is None:
            os.environ.pop("OKTIMAS_HIPPORAG_AUDIT", None)
        else:
            os.environ["OKTIMAS_HIPPORAG_AUDIT"] = old_audit


def tool_hipporag(
    op: str = "check",
    text: str = "",
    source: str = "",
    query: str = "",
    top_k: int = 5,
    passage_id: str = "",
    confirm: str = "",
) -> Dict[str, Any]:
    """Registry tool `hipporag` — never raises."""
    try:
        o = str(op or "check").strip().casefold()
        if o == "check":
            return {"ok": True, "view": check_view(), "stats": stats()}
        if o == "stats":
            return {"ok": True, **stats()}
        if o == "index":
            payload: Any
            raw = str(text or "").strip()
            if raw.startswith("[") or raw.startswith("{"):
                try:
                    payload = json.loads(raw)
                except Exception:
                    payload = [raw]
                if isinstance(payload, dict):
                    payload = [payload]
            else:
                payload = [raw] if raw else []
            return {"ok": True, **index(payload, source=source)}
        if o in ("retrieve", "search", "qa", "answer"):
            q = str(query or text or "").strip()
            if not q:
                return {"ok": False, "message": "❌ hipporag retrieve needs a query"}
            if o in ("qa", "answer"):
                return rag_qa(q, top_k=top_k)
            rows = retrieve(q, top_k=top_k)
            return {"ok": True, "rows": rows,
                    "view": "\n".join(
                        f"{r['id']} [{r['score']:.4f} / ppr {r['ppr']:.4f}] "
                        f"{r['text'][:180]}" for r in rows) or "❌ koi match nahi."}
        if o == "entities":
            return {"ok": True, "rows": entities(top_k)}
        if o == "triples":
            return {"ok": True, "rows": triples(top_k)}
        if o == "graph":
            return {"ok": True, **graph(top_k)}
        if o == "delete":
            return delete(passage_id=passage_id, source=source, confirm=confirm)
        if o == "reset":
            return reset(confirm=confirm)
        if o == "audit":
            return {"ok": True, "rows": audit(top_k)}
        if o == "verify":
            return {"ok": True, **verify()}
        if o == "demo":
            return {"ok": True, "usage": _USAGE, "stats": stats()}
        return {"ok": False, "message": f"❌ hipporag {o}: unknown op. {_USAGE}"}
    except HippoRAGError as exc:
        return {"ok": False, "error": exc.code, "message": f"❌ hipporag {exc.code}: {exc.message}"}
    except Exception as exc:
        return {"ok": False, "error": type(exc).__name__,
                "message": f"❌ hipporag {o}: {type(exc).__name__}: {str(exc)[:160]}"}


def handle_hipporag_command(text: str = "", raw: str = "") -> Any:
    """Master-brain command route for `hipporag ...`."""
    parts = str(text or "").strip().split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("hipporag", "hippo", "hipporag2"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else "check"
    rest = parts[2].strip() if len(parts) > 2 else ""
    if sub == "index":
        src = ""
        if "--source=" in rest:
            rest, src = rest.split("--source=", 1)
            src = src.strip().split()[0] if src.strip() else ""
        return tool_hipporag("index", text=rest, source=src)
    if sub in ("retrieve", "search", "qa", "answer"):
        bits = rest.split(maxsplit=1)
        q = bits[0] if bits else ""
        k = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 5
        return tool_hipporag("retrieve" if sub in ("retrieve", "search") else "qa", query=q, top_k=k)
    if sub in ("entities", "triples", "graph", "audit"):
        k = int(rest) if rest.isdigit() else 20
        return tool_hipporag(sub, top_k=k)
    if sub == "delete":
        confirm = "yes" if "confirm=yes" in rest else ""
        pid = rest.replace("confirm=yes", "").strip()
        return tool_hipporag("delete", passage_id=pid, confirm=confirm)
    if sub == "reset":
        return tool_hipporag("reset", confirm="yes" if "confirm=yes" in rest else "")
    return tool_hipporag(sub)


def hipporag_get_info() -> Dict[str, Any]:
    return {"name": "HippoRAG 2", "version": VERSION, "license": LICENSE,
            "source": SOURCE, "available": True, "functions": [
                "is_available", "index", "retrieve", "rag_qa", "entities",
                "triples", "graph", "delete", "reset", "audit", "verify",
                "tool_hipporag", "handle_hipporag_command", "hipporag_get_info"]}


__all__ = [
    "VERSION", "SOURCE", "LICENSE", "MANIFEST", "HippoRAGError",
    "is_available", "check_view", "stats", "index", "retrieve", "rag_qa",
    "entities", "triples", "graph", "delete", "reset", "audit", "verify",
    "tool_hipporag", "handle_hipporag_command", "hipporag_get_info",
]
