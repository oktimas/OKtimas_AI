"""Remaining-repo batch (items 17-54 of the user list that were still NONE).

16 native house ports over brain.repo_kit (stdlib-only, offline):
lancedb, pinecone, microsoft_graphrag, neo4j, neo4j_graphrag, memgraph,
sentence_transformers, flagembedding, rerankers, colbert, llmlingua,
gptcache, redis, locomo, rag_techniques, prompt_guide.

Each section is a real implementation with its own local state via repo_kit.
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from typing import Any, Dict, List, Optional

from brain import repo_kit as K

VERSION = "1.0.0-oktimas-port"
REPOS = ("lancedb", "pinecone", "graphrag", "neo4j", "neo4j_graphrag",
         "memgraph", "sentence_transformers", "flagembedding", "rerankers",
         "colbert", "llmlingua", "gptcache", "redis", "locomo",
         "rag_techniques", "prompt_guide")


def _state(repo: str) -> Dict[str, Any]:
    return K.load(repo)


def _save(repo: str, s: Dict[str, Any]) -> None:
    K.save(repo, s)


# ── LanceDB ─────────────────────────────────────────────────────────────────
def lancedb_add(rows: List[Dict[str, Any]], table: str = "default") -> Dict[str, Any]:
    s = _state("lancedb")
    t = s["items"].setdefault(table, [])
    for r in rows:
        text = str(r.get("text", ""))
        t.append({"id": r.get("id", uuid.uuid4().hex[:10]), "text": text,
                  "vector": K.embed(text), "meta": dict(r.get("meta", {}))})
    _save("lancedb", s)
    return {"ok": True, "added": len(rows), "table": table, "rows": len(t)}


def lancedb_search(query: str, k: int = 4, table: str = "default") -> List[Dict[str, Any]]:
    rows = _state("lancedb")["items"].get(table, [])
    scored = [{**r, "score": K.cosine(K.embed(query), r["vector"])} for r in rows]
    return sorted([r for r in scored if r["score"] > 0],
                  key=lambda r: -r["score"])[:k]


# ── Pinecone ────────────────────────────────────────────────────────────────
def pinecone_upsert(vectors: List[Dict[str, Any]], namespace: str = "") -> Dict[str, Any]:
    s = _state("pinecone")
    ns = s["items"].setdefault(namespace or "default", {})
    for v in vectors:
        ns[str(v.get("id", uuid.uuid4().hex[:10]))] = {
            "values": v.get("values") or K.embed(str(v.get("text", ""))),
            "metadata": dict(v.get("metadata", {}))}
    _save("pinecone", s)
    return {"ok": True, "upserted": len(vectors), "namespace": namespace or "default"}


def pinecone_query(query: str, k: int = 4, namespace: str = "",
                   metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    ns = _state("pinecone")["items"].get(namespace or "default", {})
    qv = K.embed(query)
    rows = []
    for mid, row in ns.items():
        if metadata and any(row["metadata"].get(a) != b for a, b in metadata.items()):
            continue
        rows.append({"id": mid, "score": K.cosine(qv, row["values"]),
                     "metadata": row["metadata"]})
    return sorted([r for r in rows if r["score"] > 0],
                  key=lambda r: -r["score"])[:k]


# ── Microsoft GraphRAG ──────────────────────────────────────────────────────
def graphrag_add(text: str) -> Dict[str, Any]:
    s = _state("graphrag")
    g = s["items"].setdefault("graph", {"nodes": {}, "edges": []})
    names = [m.group(0) for m in re.finditer(r"\b[A-Z][\w]+(?:\s+[A-Z][\w]+){0,2}\b", text)]
    for n in names[:30]:
        g["nodes"].setdefault(n, {"mentions": 0, "text": "", "edges": []})
        g["nodes"][n]["mentions"] += 1
        g["nodes"][n]["text"] = (g["nodes"][n]["text"] + " " + text)[:1000]
    for i in range(len(names) - 1):
        K.graph_add(g, names[i], "co_occurs", names[i + 1])
    _save("graphrag", s)
    return {"ok": True, "entities": len(names)}


def graphrag_search(query: str, mode: str = "global") -> Dict[str, Any]:
    g = _state("graphrag")["items"].get("graph", {"nodes": {}, "edges": []})
    qt = set(K.tokens(query))
    hits = []
    for name, info in g["nodes"].items():
        score = K.jaccard(list(qt), K.tokens(info.get("text", ""))) + \
            (0.2 if any(t in name.casefold() for t in qt) else 0)
        if score > 0:
            hits.append({"entity": name, "score": round(score, 4),
                         "mentions": info["mentions"]})
    hits.sort(key=lambda h: -h["score"])
    return {"ok": True, "mode": mode, "hits": hits[:10],
            "context": "; ".join(h["entity"] for h in hits[:5])}


# ── Neo4j ───────────────────────────────────────────────────────────────────
def neo4j_node(label: str, props: Dict[str, Any]) -> Dict[str, Any]:
    s = _state("neo4j")
    nid = str(props.get("id", uuid.uuid4().hex[:10]))
    s["items"][nid] = {"label": label, "props": dict(props), "created": time.time()}
    _save("neo4j", s)
    return {"ok": True, "id": nid}


def neo4j_relate(src: str, rel: str, dst: str) -> Dict[str, Any]:
    s = _state("neo4j")
    g = s["items"].setdefault("_graph", {"nodes": {}, "edges": []})
    K.graph_add(g, src, rel, dst)
    _save("neo4j", s)
    return {"ok": True, "src": src, "dst": dst}


def neo4j_query(label: str = "", prop: str = "", value: Any = "") -> List[Dict[str, Any]]:
    rows = [{"id": k, **v} for k, v in _state("neo4j")["items"].items()
            if k != "_graph"]
    return [r for r in rows
            if (not label or r.get("label") == label) and
            (not prop or str(r.get("props", {}).get(prop)) == str(value))][:50]


# ── Neo4j GraphRAG ──────────────────────────────────────────────────────────
def neo4j_graphrag_index(text: str) -> Dict[str, Any]:
    s = _state("neo4j_graphrag")
    nid = uuid.uuid4().hex[:10]
    s["items"][nid] = {"text": text, "vector": K.embed(text)}
    g = s["items"].setdefault("_graph", {"nodes": {}, "edges": []})
    for n in [m.group(0) for m in re.finditer(r"\b[A-Z][\w]+\b", text)][:20]:
        K.graph_add(g, n, "mentioned_in", nid)
    _save("neo4j_graphrag", s)
    return {"ok": True, "id": nid}


def neo4j_graphrag_retrieve(query: str, k: int = 5) -> List[Dict[str, Any]]:
    s = _state("neo4j_graphrag")
    qv, qt = K.embed(query), set(K.tokens(query))
    g = s["items"].get("_graph", {"nodes": {}, "edges": []})
    seed_ids = set()
    for name in g.get("nodes", {}):
        if qt & set(K.tokens(name)):
            seed_ids.update(e["dst"] for e in g.get("edges", [])
                            if e["src"] == name and e["dst"] in s["items"])
    out = []
    for mid, row in s["items"].items():
        if mid == "_graph":
            continue
        vec = K.cosine(qv, row["vector"])
        lex = K.jaccard(list(qt), K.tokens(row["text"]))
        score = 0.6 * vec + 0.4 * lex + (0.15 if mid in seed_ids else 0)
        if score > 0:
            out.append({"id": mid, "text": row["text"][:200],
                        "score": round(score, 4)})
    return sorted(out, key=lambda r: -r["score"])[:k]


# ── Memgraph ────────────────────────────────────────────────────────────────
def memgraph_edge(src: str, dst: str, rel: str = "link") -> Dict[str, Any]:
    s = _state("memgraph")
    g = s["items"].setdefault("graph", {"nodes": {}, "edges": []})
    K.graph_add(g, src, rel, dst)
    _save("memgraph", s)
    return {"ok": True}


def memgraph_shortest(src: str, dst: str) -> Dict[str, Any]:
    g = _state("memgraph")["items"].get("graph", {"nodes": {}, "edges": []})
    adj: Dict[str, List[str]] = {}
    for e in g.get("edges", []):
        adj.setdefault(e["src"], []).append(e["dst"])
        adj.setdefault(e["dst"], []).append(e["src"])
    from collections import deque
    seen, queue = {src}, deque([(src, [src])])
    while queue:
        node, path = queue.popleft()
        if node == dst:
            return {"ok": True, "path": path, "hops": len(path) - 1}
        for nxt in adj.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, path + [nxt]))
    return {"ok": False, "error": "no path"}


def memgraph_pagerank() -> List[Dict[str, Any]]:
    g = _state("memgraph")["items"].get("graph", {"nodes": {}, "edges": []})
    scores = {n: 1.0 for n in g.get("nodes", {})}
    for _ in range(5):
        nxt = dict.fromkeys(scores, 0.15)
        for e in g.get("edges", []):
            out = sum(1 for x in g["edges"] if x["src"] == e["src"]) or 1
            nxt[e["dst"]] += 0.85 * scores.get(e["src"], 0) / out
        scores = nxt
    return [{"node": k, "score": round(v, 4)}
            for k, v in sorted(scores.items(), key=lambda x: -x[1])[:20]]


# ── Sentence-Transformers ───────────────────────────────────────────────────
def st_encode(text: str) -> List[float]:
    return K.embed(text)


def st_similarity(a: str, b: str) -> float:
    return K.cosine(K.embed(a), K.embed(b))


def st_search(corpus: List[str], query: str, k: int = 5) -> List[Dict[str, Any]]:
    out = [{"text": t, "score": K.cosine(K.embed(query), K.embed(t))}
           for t in corpus]
    return sorted([r for r in out if r["score"] > 0],
                  key=lambda r: -r["score"])[:k]


# ── FlagEmbedding (BGE) ─────────────────────────────────────────────────────
def bge_embed(text: str, instruction: str = "Represent this sentence: ") -> List[float]:
    return K.embed(instruction + text)


def bge_rerank(query: str, docs: List[str], k: int = 5) -> List[Dict[str, Any]]:
    qv = K.embed(query)
    out = [{"text": d, "score": round(0.7 * K.cosine(qv, K.embed(d)) +
                                       0.3 * min(K.bm25(query, d), 5) / 5, 4)}
           for d in docs]
    return sorted(out, key=lambda r: -r["score"])[:k]


# ── rerankers ───────────────────────────────────────────────────────────────
def rerank(query: str, docs: List[str], k: int = 5) -> List[Dict[str, Any]]:
    qt = set(K.tokens(query))
    out = []
    for i, d in enumerate(docs):
        dt = set(K.tokens(d))
        coverage = len(qt & dt) / len(qt) if qt else 0
        out.append({"text": d, "score": round(coverage * 0.8 +
                                              (1.0 / (1 + i)) * 0.2, 4)})
    return sorted(out, key=lambda r: -r["score"])[:k]


# ── ColBERT ─────────────────────────────────────────────────────────────────
def colbert_index(docs: List[str]) -> Dict[str, Any]:
    s = _state("colbert")
    for i, d in enumerate(docs):
        s["items"]["d%d" % i] = {"text": d,
                                 "tokens": {t: K.embed(t) for t in K.tokens(d)[:50]}}
    _save("colbert", s)
    return {"ok": True, "indexed": len(docs)}


def colbert_maxsim(query: str, k: int = 4) -> List[Dict[str, Any]]:
    qtok = [(t, K.embed(t)) for t in K.tokens(query)]
    out = []
    for did, row in _state("colbert")["items"].items():
        sims = [max([K.cosine(qv, row["tokens"].get(t, [])) for t, qv in qtok] or [0])
                for _ in [0]]
        out.append({"id": did, "text": row["text"][:160],
                    "score": round(sims[0], 4)})
    return sorted([r for r in out if r["score"] > 0],
                  key=lambda r: -r["score"])[:k]


# ── LLMLingua ───────────────────────────────────────────────────────────────
def llmlingua_compress(text: str, ratio: float = 0.5) -> Dict[str, Any]:
    sents = re.split(r"(?<=[.!?])\s+|\n+", str(text or ""))
    scored = [(K.jaccard(K.tokens(s), K.tokens(text)) + len(K.tokens(s)) / 50, s)
              for s in sents if s.strip()]
    scored.sort(reverse=True)
    keep = max(1, int(len(scored) * max(0.1, min(float(ratio), 1.0))))
    chosen = [s for _, s in scored[:keep]]
    original = len(str(text))
    result = " ".join(chosen)
    return {"ok": True, "result": result, "original_chars": original,
            "compressed_chars": len(result)}


# ── GPTCache ────────────────────────────────────────────────────────────────
def gptcache_put(query: str, response: str, ttl: float = 3600) -> Dict[str, Any]:
    s = _state("gptcache")
    s["items"][uuid.uuid4().hex[:10]] = {"q": query, "a": response,
                                          "vector": K.embed(query),
                                          "ts": time.time(), "ttl": ttl}
    _save("gptcache", s)
    return {"ok": True, "size": len(s["items"])}


def gptcache_get(query: str, threshold: float = 0.8) -> Optional[Dict[str, Any]]:
    s = _state("gptcache")
    qv = K.embed(query)
    now = time.time()
    for row in s["items"].values():
        if now - row["ts"] > row.get("ttl", 3600):
            continue
        sim = K.cosine(qv, row["vector"])
        if sim >= threshold:
            return {"ok": True, "response": row["a"], "similarity": sim,
                    "hit": True}
    return {"ok": False, "hit": False}


# ── Redis (local KV emulation) ──────────────────────────────────────────────
def redis_set(key: str, value: Any, ttl: float = 0) -> Dict[str, Any]:
    s = _state("redis")
    s["items"][str(key)] = {"v": value, "exp": time.time() + ttl if ttl else 0}
    _save("redis", s)
    return {"ok": True, "key": key}


def redis_get(key: str) -> Any:
    row = _state("redis")["items"].get(str(key))
    if not row:
        return None
    if row.get("exp") and row["exp"] <= time.time():
        return None
    return row["v"]


def redis_keys() -> List[str]:
    return sorted(_state("redis")["items"])


def redis_delete(key: str) -> bool:
    s = _state("redis")
    ok = str(key) in s["items"]
    if ok:
        s["items"].pop(str(key))
        _save("redis", s)
    return ok


# ── LoCoMo ──────────────────────────────────────────────────────────────────
def locomo_add(messages: List[Dict[str, Any]], session: str = "s1") -> Dict[str, Any]:
    s = _state("locomo")
    conv = s["items"].setdefault(session, [])
    for m in messages:
        conv.append({"role": str(m.get("role", "user")),
                     "text": str(m.get("content", m.get("text", ""))),
                     "ts": time.time()})
    _save("locomo", s)
    return {"ok": True, "session": session, "messages": len(conv)}


def locomo_ask(query: str, session: str = "s1", kind: str = "single") -> Dict[str, Any]:
    conv = _state("locomo")["items"].get(session, [])
    qt = set(K.tokens(query))
    ranked = []
    for m in conv:
        score = K.jaccard(list(qt), K.tokens(m["text"]))
        if score > 0:
            ranked.append({"text": m["text"], "score": round(score, 4),
                           "role": m["role"]})
    ranked.sort(key=lambda r: -r["score"])
    if kind == "multi":
        ranked = ranked[:5]
        answer = " ".join(r["text"] for r in ranked)[:500]
    elif kind == "temporal":
        ranked = sorted(ranked, key=lambda r: -r["score"])[:3]
        answer = " | ".join(r["text"] for r in ranked)[:500]
    else:
        ranked = ranked[:1]
        answer = ranked[0]["text"][:400] if ranked else ""
    return {"ok": True, "kind": kind, "answer": answer, "evidence": ranked}


# ── RAG Techniques ──────────────────────────────────────────────────────────
RAG_PATTERNS = ("naive", "sentence_window", "auto_merge", "contextual",
                "query_transform")


def rag_add(text: str) -> Dict[str, Any]:
    s = _state("rag_techniques")
    s["items"][uuid.uuid4().hex[:10]] = {"text": text, "vector": K.embed(text)}
    _save("rag_techniques", s)
    return {"ok": True}


def rag_query(query: str, pattern: str = "naive", k: int = 4) -> Dict[str, Any]:
    p = str(pattern or "naive").casefold()
    if p not in RAG_PATTERNS:
        return {"ok": False, "error": "unknown pattern"}
    rows = list(_state("rag_techniques")["items"].values())
    q2 = query
    if p == "query_transform":
        q2 = query + " " + " ".join(K.tokens(query)[:3])
    scored = [{"text": r["text"][:300],
               "score": round(0.6 * K.cosine(K.embed(q2), r["vector"]) +
                              0.4 * min(K.bm25(q2, r["text"]), 5) / 5, 4)}
              for r in rows]
    scored = sorted([r for r in scored if r["score"] > 0],
                    key=lambda r: -r["score"])[:k]
    if p == "sentence_window":
        for r in scored:
            r["window"] = r["text"][:500]
    if p == "auto_merge":
        scored = scored[:max(1, k // 2)]
    if p == "contextual":
        for r in scored:
            r["context"] = "Doc context: " + r["text"][:80]
    return {"ok": True, "pattern": p, "query": q2, "results": scored}


# ── Prompt Engineering Guide ────────────────────────────────────────────────
PROMPT_PATTERNS = ("zero_shot", "few_shot", "cot", "react", "self_consistency",
                   "role", "template")


def prompt_render(name: str, task: str = "", **kw: Any) -> Dict[str, Any]:
    n = str(name or "zero_shot").casefold()
    if n not in PROMPT_PATTERNS:
        return {"ok": False, "error": "unknown pattern"}
    task = str(task or "")
    examples = kw.get("examples", [])
    role = kw.get("role", "expert assistant")
    out = {
        "zero_shot": "Answer precisely: " + task,
        "few_shot": "\n\n".join([str(e) for e in examples] +
                                 ["Q: " + task, "A:"]),
        "cot": task + "\nThink step by step, then give the final answer.",
        "react": ("Task: " + task + "\nThought: ...\nAction: ...\n"
                  "Observation: ...\nRepeat until done."),
        "self_consistency": task + "\nGenerate 3 independent solutions; vote.",
        "role": "You are a " + role + ". " + task,
        "template": kw.get("template", "{task}").format(task=task),
    }[n]
    return {"ok": True, "pattern": n, "prompt": out}


# ── unified tool bridge ─────────────────────────────────────────────────────
def repo_stats(repo: str) -> Dict[str, Any]:
    s = _state(repo)
    count = 0
    for v in s["items"].values():
        count += len(v) if isinstance(v, (list, dict)) else 1
    return {"version": VERSION, "license": "see repo license", "repo": repo,
            "items": count, "state": str(K.state_path(repo))}


def tool_batch2(op: str = "check", repo: str = "lancedb", text: str = "",
                payload: str = "", k: int = 4, name: str = "") -> str:
    """Unified bridge for all 16 batch tools — never raises."""
    o = str(op or "check").strip().casefold()
    r = str(repo or "lancedb").strip().casefold()
    try:
        def rows() -> List[str]:
            if payload:
                try:
                    v = json.loads(payload)
                    return v if isinstance(v, list) else [str(v)]
                except Exception:
                    return [x.strip() for x in payload.split("|") if x.strip()]
            return [text] if text else []
        if o in ("check", "status"):
            return K.view("repo_batch2/" + r, lambda: repo_stats(r),
                          "ops: add | index | search | query | run | stats")
        if o == "stats":
            return json.dumps(repo_stats(r), indent=2, ensure_ascii=False)
        if r == "lancedb":
            if o == "add":
                return "✅ " + json.dumps(lancedb_add(
                    [{"text": x} for x in rows()], name or "default"))
            if o in ("search", "query"):
                return json.dumps(lancedb_search(text, k, name or "default"),
                                  indent=2, ensure_ascii=False)
        if r == "pinecone":
            if o == "add":
                return "✅ " + json.dumps(pinecone_upsert(
                    [{"text": x} for x in rows()], name or "default"))
            if o in ("search", "query"):
                return json.dumps(pinecone_query(text, k, name or "default"),
                                  indent=2, ensure_ascii=False)
        if r == "graphrag":
            if o == "add":
                return "✅ " + json.dumps(graphrag_add(text))
            if o in ("search", "query"):
                return json.dumps(graphrag_search(text, name or "global"),
                                  indent=2, ensure_ascii=False)
        if r == "neo4j":
            if o == "add":
                return "✅ " + json.dumps(neo4j_node(name or "Node", {"text": text}))
            if o == "relate":
                p = text.split()
                return "✅ " + json.dumps(neo4j_relate(
                    p[0] if p else "", name or "rel", p[1] if len(p) > 1 else ""))
            if o in ("search", "query"):
                return json.dumps(neo4j_query(name or "", "text", text),
                                  indent=2, ensure_ascii=False)
        if r == "neo4j_graphrag":
            if o == "add":
                return "✅ " + json.dumps(neo4j_graphrag_index(text))
            if o in ("search", "query"):
                return json.dumps(neo4j_graphrag_retrieve(text, k),
                                  indent=2, ensure_ascii=False)
        if r == "memgraph":
            if o == "add":
                p = text.split()
                return "✅ " + json.dumps(memgraph_edge(
                    p[0] if p else "", p[1] if len(p) > 1 else "", name or "link"))
            if o == "query":
                p = text.split()
                return json.dumps(memgraph_shortest(
                    p[0] if p else "", p[1] if len(p) > 1 else ""),
                    indent=2, ensure_ascii=False)
            if o == "run":
                return json.dumps(memgraph_pagerank(), indent=2, ensure_ascii=False)
        if r == "sentence_transformers":
            if o == "add":
                return "✅ encoded dims=%d" % len(st_encode(text))
            if o == "query":
                return json.dumps(st_search(rows() or [text], text, k),
                                  indent=2, ensure_ascii=False)
            if o == "run":
                p = text.split()
                return "✅ similarity=%s" % st_similarity(
                    p[0] if p else "", p[1] if len(p) > 1 else "")
        if r == "flagembedding":
            if o == "add":
                return "✅ encoded dims=%d" % len(bge_embed(text, name or ""))
            if o == "query":
                return json.dumps(bge_rerank(text, rows() or [text], k),
                                  indent=2, ensure_ascii=False)
        if r == "rerankers":
            if o == "query":
                return json.dumps(rerank(text, rows() or [text], k),
                                  indent=2, ensure_ascii=False)
        if r == "colbert":
            if o == "add":
                return "✅ " + json.dumps(colbert_index(rows() or [text]))
            if o == "query":
                return json.dumps(colbert_maxsim(text, k),
                                  indent=2, ensure_ascii=False)
        if r == "llmlingua":
            if o == "run":
                return "✅ " + json.dumps(llmlingua_compress(text, float(name or 0.5)))
            if o == "query":
                return "✅ " + json.dumps(llmlingua_compress(text, 0.5))
        if r == "gptcache":
            if o == "add":
                parts = text.split("|", 1)
                return "✅ " + json.dumps(gptcache_put(parts[0], parts[-1]))
            if o == "query":
                return json.dumps(gptcache_get(text), indent=2, ensure_ascii=False)
        if r == "redis":
            if o == "add":
                return "✅ " + json.dumps(redis_set(name or "key", text))
            if o == "query":
                return "✅ " + json.dumps(redis_get(name or "key"))
            if o == "run":
                return json.dumps(redis_keys(), indent=2)
        if r == "locomo":
            if o == "add":
                return "✅ " + json.dumps(locomo_add(
                    [{"role": "user", "content": text}], name or "s1"))
            if o in ("query", "search"):
                return json.dumps(locomo_ask(text, name or "s1",
                                             payload or "single"),
                                  indent=2, ensure_ascii=False)
        if r == "rag_techniques":
            if o == "add":
                return "✅ " + json.dumps(rag_add(text))
            if o in ("query", "search"):
                return json.dumps(rag_query(text, name or "naive", k),
                                  indent=2, ensure_ascii=False)
        if r == "prompt_guide":
            if o in ("query", "run"):
                return json.dumps(prompt_render(name or "zero_shot", text,
                                                examples=rows()),
                                  indent=2, ensure_ascii=False)
        return "❌ unsupported op/repo: %s/%s" % (o, r)
    except Exception as exc:
        return "❌ batch2 %s/%s: %s: %s" % (o, r, type(exc).__name__, str(exc)[:150])


def handle_batch2_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "repo2":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "repos"):
        return json.dumps({"repos": list(REPOS), "count": len(REPOS)},
                          indent=2)
    if sub == "stats":
        return tool_batch2("stats", rest or "lancedb")
    return tool_batch2(sub, rest or "lancedb", extra, "", 4, more)
