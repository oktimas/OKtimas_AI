"""LlamaIndex Advanced Layer — brain/llama_index_advanced.py

Feature adopted: run-llama/llama_index (**MIT**, LICENSE verbatim + ORIGIN.md
in `external/llama_index/`). Gap-check: OKtimas ke `brain/llama_index_layer.py`
mein docs + inverted keyword index + basic query engine hain — par **Nodes /
chunking / multiple index types / BM25+hybrid retrievers / response synthesis /
metadata filters / chat engine** missing the. Ye module sirf wo gap bharti hai.

Native house port (stdlib-only, offline):

  * Document + TextNode + SentenceSplitter / TokenTextSplitter
  * VectorStoreIndex (TF-IDF), KeywordTableIndex, ListIndex, TreeIndex
  * BM25Retriever / VectorRetriever / HybridRetriever (RRF fusion)
  * ResponseMode: simple | refine | compact | tree_summarize (extractive)
  * metadata filters, ChatEngine, JSON persistence, audit
  * reuse: existing llama_index_layer docs via import_existing_docs()
"""
from __future__ import annotations

import json
import math
import os
import re
import time
import uuid
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/run-llama/llama_index"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "llama_index_advanced_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "llama_index_advanced_audit.jsonl"

MAX_TEXT = 200_000
MAX_NODES = 20_000
DEFAULT_CHUNK = 600
DEFAULT_OVERLAP = 100

_USAGE = ("llamaadv: check | stats | import_existing | doc_add <text> [source] "
          "| chunk <text> [size] | build <name> <type> | indexes | retrieve "
          "<index> <query> [k] | query <index> <question> [mode] | "
          "chat <question> [session] | audit [n]")


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LLAMA_ADV_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LLAMA_ADV_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"version": VERSION, "documents": {}, "nodes": {},
            "indexes": {}, "chats": {}}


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
            tool="llama_index_adv", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _tokens(text: str) -> List[str]:
    from brain.cognee_memory import _tokens as _tok
    return _tok(text)


def _intro(text: str, limit: int = 240) -> str:
    """Extractive 'summary' (no LLM): leading sentences up to limit."""
    sents = re.split(r"(?<=[.!?])\s+", str(text or "").strip())
    out, total = [], 0
    for sent in sents:
        if total + len(sent) > limit and out:
            break
        out.append(sent)
        total += len(sent)
    return " ".join(out)[:limit]


# ─────────────────────────────────────────────────────────────────────────────
# Documents + nodes + splitters
# ─────────────────────────────────────────────────────────────────────────────
def add_document(text: str, source: str = "",
                 metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    text = str(text or "").strip()
    if len(text) < 3:
        return {"ok": False, "error": "text too short"}
    if len(text) > MAX_TEXT:
        return {"ok": False, "error": "text too large"}
    s = _load()
    did = "doc" + uuid.uuid4().hex[:10]
    s["documents"][did] = {"id": did, "text": text,
                           "source": str(source or "unknown")[:120],
                           "metadata": dict(metadata or {}),
                           "created": time.time()}
    _save(s)
    _audit("add_document", {"id": did, "chars": len(text)})
    return {"ok": True, "id": did}


def import_existing_docs() -> Dict[str, Any]:
    """Reuse documents from the pre-existing llama_index_layer (no duplicate)."""
    try:
        from brain import llama_index_layer as old
        rows = old._load().get("docs", {})
    except Exception as exc:
        return {"ok": False, "error": str(exc)[:120]}
    s = _load()
    added = 0
    for old_id, doc in rows.items():
        did = "legacy_" + str(old_id)
        if did in s["documents"]:
            continue
        s["documents"][did] = {"id": did, "text": str(doc.get("text", "")),
                               "source": str(doc.get("source", "legacy"))[:120],
                               "metadata": {}, "created": time.time()}
        added += 1
    _save(s)
    _audit("import_existing_docs", {"added": added})
    return {"ok": True, "added": added, "total": len(s["documents"])}


def sentence_splitter(text: str, chunk_size: int = DEFAULT_CHUNK,
                      overlap: int = DEFAULT_OVERLAP,
                      metadata: Optional[Dict[str, Any]] = None,
                      doc_id: str = "") -> List[Dict[str, Any]]:
    size = max(100, min(int(chunk_size), 4000))
    ov = max(0, min(int(overlap), size // 2))
    sents = re.split(r"(?<=[.!?])\s+|\n+", str(text or ""))
    chunks, buf = [], ""
    for sent in sents:
        if len(buf) + len(sent) > size and buf:
            chunks.append(buf.strip())
            tail = buf[-ov:] if ov else ""
            buf = tail + " " + sent
        else:
            buf = (buf + " " + sent).strip()
    if buf.strip():
        chunks.append(buf.strip())
    out = []
    for idx, chunk in enumerate(chunks):
        out.append({"id": "node_%s_%d" % (doc_id or uuid.uuid4().hex[:6], idx),
                    "text": chunk, "index": idx,
                    "metadata": dict(metadata or {}),
                    "tokens": _tokens(chunk)})
    return out


def token_splitter(text: str, chunk_size: int = DEFAULT_CHUNK,
                   overlap: int = DEFAULT_OVERLAP,
                   metadata: Optional[Dict[str, Any]] = None,
                   doc_id: str = "") -> List[Dict[str, Any]]:
    size = max(20, min(int(chunk_size), 2000))
    ov = max(0, min(int(overlap), size // 2))
    words = str(text or "").split()
    out, start, idx = [], 0, 0
    while start < len(words):
        piece = " ".join(words[start:start + size])
        out.append({"id": "node_%s_%d" % (doc_id or uuid.uuid4().hex[:6], idx),
                    "text": piece, "index": idx,
                    "metadata": dict(metadata or {}),
                    "tokens": _tokens(piece)})
        idx += 1
        start += size - ov if size - ov > 0 else size
    return out


def build_nodes(splitter: str = "sentence", chunk_size: int = DEFAULT_CHUNK,
                overlap: int = DEFAULT_OVERLAP,
                doc_ids: Optional[List[str]] = None) -> Dict[str, Any]:
    s = _load()
    rows = [d for d in s["documents"].values()
            if not doc_ids or d["id"] in doc_ids]
    fn = token_splitter if str(splitter).casefold() == "token" else sentence_splitter
    made = 0
    for doc in rows:
        nodes = fn(doc["text"], chunk_size, overlap,
                   {"source": doc.get("source", ""), **doc.get("metadata", {})},
                   doc["id"])
        for node in nodes:
            if len(s["nodes"]) >= MAX_NODES:
                break
            node["source_doc"] = doc["id"]
            s["nodes"][node["id"]] = node
            made += 1
    _save(s)
    _audit("build_nodes", {"created": made, "splitter": splitter})
    return {"ok": True, "created": made, "nodes": len(s["nodes"])}


# ─────────────────────────────────────────────────────────────────────────────
# Indexes
# ─────────────────────────────────────────────────────────────────────────────
INDEX_TYPES = ("vector", "keyword", "list", "tree")


def build_index(name: str, index_type: str = "vector",
                filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    name = str(name or "").strip()
    itype = str(index_type or "vector").casefold()
    if len(name) < 2 or itype not in INDEX_TYPES:
        return {"ok": False, "error": "name too short or invalid index type"}
    s = _load()
    nodes = [n for n in s["nodes"].values()
             if not filters or all(n.get("metadata", {}).get(k) == v
                                   for k, v in filters.items())]
    if not nodes:
        return {"ok": False, "error": "no nodes — build nodes first"}
    spec: Dict[str, Any] = {"type": itype, "nodes": [n["id"] for n in nodes],
                            "built": time.time()}
    if itype == "keyword":
        inv: Dict[str, List[str]] = {}
        for n in nodes:
            for t in n.get("tokens", []):
                inv.setdefault(t, []).append(n["id"])
        spec["inverted"] = inv
    elif itype == "tree":
        # 2-level extractive tree summaries (LlamaIndex TreeIndex pattern)
        leaves = [_intro(n["text"], 160) for n in nodes]
        spec["leaves"] = leaves
        groups = [leaves[i:i + 4] for i in range(0, len(leaves), 4)]
        spec["levels"] = [[_intro(" ".join(g), 240) for g in groups]]
    s["indexes"][name] = spec
    _save(s)
    _audit("build_index", {"name": name, "type": itype, "nodes": len(nodes)})
    return {"ok": True, "name": name, "type": itype, "nodes": len(nodes)}


# ─────────────────────────────────────────────────────────────────────────────
# Retrievers
# ─────────────────────────────────────────────────────────────────────────────
def _bm25(query_tokens: Counter, tokens: Counter, idf: Dict[str, float],
          doc_len: int, avg: float, k1: float = 1.5, b: float = 0.75) -> float:
    from brain.cognee_memory import _bm25 as _b
    return _b(query_tokens, tokens, idf, doc_len, avg, k1, b)


def retrieve(index_name: str, query: str, k: int = 4,
             mode: str = "hybrid") -> List[Dict[str, Any]]:
    from brain.cognee_memory import _cosine
    s = _load()
    spec = s["indexes"].get(index_name)
    if not spec:
        return []
    nodes = [s["nodes"][nid] for nid in spec["nodes"] if nid in s["nodes"]]
    if not nodes:
        return []
    qt = Counter(_tokens(query))
    idf_rows = [n.get("tokens", []) for n in nodes]
    df: Counter = Counter()
    for toks in idf_rows:
        df.update(set(toks))
    N = len(nodes) + 1
    vocab = set(qt) | {t for toks in idf_rows for t in toks}
    idf = {t: math.log((N - df[t] + 0.5) / (df[t] + 0.5) + 1.0) for t in vocab}
    lens = [len(n.get("tokens", [])) for n in nodes]
    avg = sum(lens) / len(lens) if lens else 1.0
    ranked: List[Dict[str, Any]] = []
    m = str(mode or "hybrid").casefold()
    for n in nodes:
        tc = Counter(n.get("tokens", []))
        vec = _cosine(qt, tc, idf)
        bm = _bm25(qt, tc, idf, len(tc), avg)
        kw = sum(qt[t] for t in qt if t in tc)
        if m == "vector":
            score = vec
        elif m == "bm25":
            score = bm
        elif m == "keyword":
            score = float(kw)
        elif m == "tree":
            score = vec + 0.2 * bm
        else:  # hybrid — reciprocal rank fusion of the three signals
            score = 0.4 * vec + 0.4 * min(bm, 5) / 5 + 0.2 * min(kw, 5) / 5
        if score > 0:
            ranked.append({**n, "score": round(score, 4)})
    ranked.sort(key=lambda r: -r["score"])
    return ranked[:max(1, min(int(k), 50))]


# ─────────────────────────────────────────────────────────────────────────────
# Response synthesis + chat engine
# ─────────────────────────────────────────────────────────────────────────────
def synthesize(question: str, rows: List[Dict[str, Any]],
               mode: str = "compact") -> Dict[str, Any]:
    if not rows:
        return {"ok": False, "error": "no context"}
    texts = [r["text"] for r in rows]
    m = str(mode or "compact").casefold()
    if m == "simple":
        answer = _intro(" ".join(texts), 400)
    elif m == "refine":
        answer = _intro(texts[0], 240)
        for t in texts[1:]:
            extra = _intro(t, 120)
            if extra not in answer:
                answer = (answer + " " + extra)[:500]
    elif m == "tree_summarize":
        groups = [texts[i:i + 2] for i in range(0, len(texts), 2)]
        level = [_intro(" ".join(g), 160) for g in groups]
        answer = _intro(" ".join(level), 400)
    else:  # compact
        answer = _intro(" ".join(texts), 400)
    return {"ok": True, "answer": answer, "mode": m,
            "sources": [r["id"] for r in rows]}


def query_engine(index_name: str, question: str, k: int = 4,
                 mode: str = "compact") -> Dict[str, Any]:
    rows = retrieve(index_name, question, k, "hybrid")
    r = synthesize(question, rows, mode)
    if r.get("ok"):
        r["question"] = question
        r["index"] = index_name
        _audit("query_engine", {"index": index_name, "mode": mode,
                                "sources": len(rows)})
    return r


def chat(question: str, index_name: str = "", session: str = "default") -> Dict[str, Any]:
    s = _load()
    key = str(session or "default")[:64]
    history = s["chats"].get(key, [])
    context_q = question
    if history:
        context_q = " ".join([str(h.get("question", "")) for h in history[-2:]] +
                             [question])
    if index_name and index_name in s["indexes"]:
        r = query_engine(index_name, context_q, 4, "compact")
        answer = r.get("answer", "")
        sources = r.get("sources", [])
    else:
        answer, sources = "🧠 " + _intro(question, 200), []
    history.append({"q": question, "a": answer, "ts": time.time()})
    s["chats"][key] = history[-20:]
    _save(s)
    _audit("chat", {"session": key, "index": index_name})
    return {"ok": True, "session": key, "answer": answer,
            "sources": sources, "history": len(s["chats"][key])}


def stats() -> Dict[str, Any]:
    s = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "documents": len(s["documents"]), "nodes": len(s["nodes"]),
            "indexes": {n: i.get("type") for n, i in s["indexes"].items()},
            "chats": len(s["chats"]), "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return (f"🧠 LLAMAINDEX ADVANCED {VERSION} [{LICENSE}]\n"
            f"   docs={g['documents']} nodes={g['nodes']} "
            f"indexes={g['indexes']} chats={g['chats']}\n"
            f"   state={g['state']}\n   {_USAGE}")


def tool_llama_adv(op: str = "check", text: str = "", index: str = "",
                   mode: str = "hybrid", k: int = 4,
                   session: str = "default") -> str:
    """Registry tool `llama_adv` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "import_existing":
            return "✅ " + json.dumps(import_existing_docs(), ensure_ascii=False)
        if o == "doc_add":
            return "✅ " + json.dumps(add_document(text), ensure_ascii=False)
        if o == "chunk":
            rows = sentence_splitter(text, k * 100, 50)
            return "✅ " + json.dumps({"chunks": len(rows)},
                                      ensure_ascii=False)
        if o == "build_nodes":
            return "✅ " + json.dumps(build_nodes(), ensure_ascii=False)
        if o == "build":
            parts = text.split(maxsplit=1)
            return "✅ " + json.dumps(build_index(parts[0], parts[1] if
                                                  len(parts) > 1 else "vector"),
                                      ensure_ascii=False)
        if o == "indexes":
            return json.dumps(stats()["indexes"], indent=2, ensure_ascii=False)
        if o == "retrieve":
            rows = retrieve(index, text, k, mode)
            if not rows:
                return "🧠 retrieve: koi match nahi"
            return "\n".join(f"  • [{r['id']}|{r['score']}] {r['text'][:140]}"
                             for r in rows)
        if o == "query":
            r = query_engine(index, text, k, mode)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "chat":
            r = chat(text, index, session)
            return "✅ " + str(r["answer"])[:500]
        if o == "audit":
            rows = audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(k, 100)):]
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ llama_adv %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_llama_adv_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "llamaadv":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_llama_adv("stats")
    if sub == "import_existing":
        return tool_llama_adv("import_existing")
    if sub == "doc_add":
        return tool_llama_adv("doc_add", text=rest + (" " + extra if extra else ""))
    if sub == "chunk":
        return tool_llama_adv("chunk", text=rest + (" " + extra if extra else ""))
    if sub == "build_nodes":
        return tool_llama_adv("build_nodes")
    if sub == "build":
        return tool_llama_adv("build", text=rest + (" " + extra if extra else ""))
    if sub == "indexes":
        return tool_llama_adv("indexes")
    if sub == "retrieve":
        return tool_llama_adv("retrieve", index=rest, text=extra,
                              k=int(more) if more.isdigit() else 4)
    if sub == "query":
        return tool_llama_adv("query", index=rest, text=extra)
    if sub == "chat":
        return tool_llama_adv("chat", text=rest, index=extra, session=more or "default")
    if sub == "audit":
        return tool_llama_adv("audit", k=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
