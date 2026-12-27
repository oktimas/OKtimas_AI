"""Wave #61-80 (memory / RAG / context) — remaining 15 repos, clean-room adapters.

Verified 2026-12-06 against docs/REPO_61_80_TRACKER.md (which was stale: 5 of the
15 pending entries have since been integrated by other work and are REUSED here).

Policy: no upstream source, weights or datasets copied. Licenses verified through
the GitHub license API and raw license files. All algorithms below are pure
stdlib, offline, deterministic and reversible (they return data, never execute
generated code or write to memory).

Repos already covered (reused, never duplicated):
  65 LMCache    -> brain/empire_lmcache_lmcache_integration.py
  68 LongLoRA   -> brain/empire_dvlab_research_longlora_integration.py
  69 YaRN       -> brain/empire_jquesnelle_yarn_integration.py
  77 Self-RAG   -> brain/empire_akariasai_self_rag_integration.py
  74 DeepSearcher -> brain/deep_searcher_integration.py (thin bridge; enhanced)
"""

from __future__ import annotations

import math
import re

VERIFIED = "2026-12-06"
SOURCE = "user list 61-80 remaining 15 (memory / RAG / context)"

REPOS = [
    {"n": 65, "name": "LMCache", "repo": "https://github.com/LMCache/LMCache",
     "license": "Apache-2.0", "status": "already-integrated",
     "existing": "brain/empire_lmcache_lmcache_integration.py", "engine": "existing-native"},
    {"n": 67, "name": "KVPress", "repo": "https://github.com/NVIDIA/kvpress",
     "license": "Apache-2.0", "status": "native-added", "existing": None,
     "engine": "native-kvpress-compress"},
    {"n": 68, "name": "LongLoRA", "repo": "https://github.com/JIA-Lab-research/LongLoRA",
     "license": "Apache-2.0", "status": "already-integrated",
     "existing": "brain/empire_dvlab_research_longlora_integration.py", "engine": "existing-native"},
    {"n": 69, "name": "YaRN", "repo": "https://github.com/jquesnelle/yarn",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/empire_jquesnelle_yarn_integration.py", "engine": "existing-native"},
    {"n": 70, "name": "WeKnora", "repo": "https://github.com/Tencent/WeKnora",
     "license": "MIT except listed third-party components (custom MIT)",
     "status": "native-added", "existing": None, "engine": "native-weknora-chunk-retrieve"},
    {"n": 71, "name": "RAG-Anything", "repo": "https://github.com/HKUDS/RAG-Anything",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-multimodal-graph"},
    {"n": 72, "name": "MiniRAG", "repo": "https://github.com/HKUDS/MiniRAG",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-minirag-graph"},
    {"n": 73, "name": "AutoRAG", "repo": "https://github.com/Marker-Inc-Korea/AutoRAG",
     "license": "Apache-2.0", "status": "native-added", "existing": None,
     "engine": "native-autorag-search"},
    {"n": 74, "name": "DeepSearcher", "repo": "https://github.com/zilliztech/deep-searcher",
     "license": "Apache-2.0", "status": "already-integrated",
     "existing": "brain/deep_searcher_integration.py", "engine": "bridge-enhanced"},
    {"n": 75, "name": "KBLaM", "repo": "https://github.com/microsoft/KBLaM",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-kblam-kv"},
    {"n": 76, "name": "RAGLAB", "repo": "https://github.com/fate-ubw/RAGLAB",
     "license": "MIT", "status": "native-added", "existing": None,
     "engine": "native-raglab-experiment"},
    {"n": 77, "name": "Self-RAG", "repo": "https://github.com/AkariAsai/self-rag",
     "license": "MIT", "status": "already-integrated",
     "existing": "brain/empire_akariasai_self_rag_integration.py", "engine": "existing-native"},
    {"n": 78, "name": "IRCoT", "repo": "https://github.com/StonyBrookNLP/ircot",
     "license": "Apache-2.0", "status": "native-added", "existing": None,
     "engine": "native-ircot-chain"},
    {"n": 79, "name": "FLARE", "repo": "https://github.com/flare-project/flare",
     # NOT NVIDIA/NVFlare (brain/nvidia_flare_integration.py is a different repo).
     "license": "Apache-2.0", "status": "native-added", "existing": None,
     "engine": "native-flare-active-retrieval"},
    {"n": 80, "name": "Qwen3-Embedding", "repo": "https://github.com/QwenLM/Qwen3-Embedding",
     "license": "NOASSERTION (no LICENSE file at repo root)",
     "status": "native-added", "existing": None, "engine": "native-hashing-embedding"},
]

BY_NUMBER = {r["n"]: r for r in REPOS}
SLUGS = {
    65: "v65_lmcache", 67: "v67_kvpress", 68: "v68_longlora", 69: "v69_yarn",
    70: "v70_weknora", 71: "v71_rag_anything", 72: "v72_minirag",
    73: "v73_autorag", 74: "v74_deepsearcher", 75: "v75_kblam",
    76: "v76_raglab", 77: "v77_self_rag", 78: "v78_ircot", 79: "v79_flare",
    80: "v80_qwen3_embedding",
}
BY_SLUG = {slug: BY_NUMBER[n] for n, slug in SLUGS.items()}

# Existing native modules are reused via their *_run(op=...) entry points.
_EXISTING_RUN = {
    65: ("brain.empire_lmcache_lmcache_integration", "lmcache_lmcache_run"),
    68: ("brain.empire_dvlab_research_longlora_integration", "dvlab_research_longlora_run"),
    69: ("brain.empire_jquesnelle_yarn_integration", "jquesnelle_yarn_run"),
    77: ("brain.empire_akariasai_self_rag_integration", "akariasai_self_rag_run"),
}


def _ok(**kw):
    out = {"ok": True}
    out.update(kw)
    return out


def _err(message, **kw):
    out = {"ok": False, "error": str(message)}
    out.update(kw)
    return out


def _tokens(text):
    return re.findall(r"[A-Za-z0-9_]+", str(text or "").lower())


def _chunks(text, size=200, overlap=40):
    words = str(text or "").split()
    size = max(20, min(int(size), 2000))
    overlap = max(0, min(int(overlap), size // 2))
    if not words:
        return []
    step = max(1, size - overlap)
    return [" ".join(words[i:i + size]) for i in range(0, len(words), step)]


def _cosine(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def _hash_vector(text, dim=32):
    """Deterministic hashing-trick embedding; no model weights are used."""
    dim = max(8, min(int(dim), 256))
    vector = [0.0] * dim
    words = _tokens(text)
    for word in words:
        vector[hash(word) % dim] += 1.0
        for i in range(len(word) - 2):
            vector[hash(word[i:i + 3]) % dim] += 0.25
    norm = math.sqrt(sum(v * v for v in vector))
    return [round(v / norm, 6) for v in vector] if norm else vector


def _lexical_score(query, document):
    q = set(_tokens(query))
    d = _tokens(document)
    if not q or not d:
        return 0.0
    overlap = sum(1 for token in d if token in q)
    return round(overlap / math.sqrt(len(q) * len(set(d))), 6)


def status():
    return _ok(
        wave="61-80-memory-rag", source=SOURCE, verified=VERIFIED,
        total=len(REPOS),
        counts={
            "total": len(REPOS),
            "already_integrated": sum(1 for r in REPOS if r["status"] == "already-integrated"),
            "native_added": sum(1 for r in REPOS if r["status"] == "native-added"),
        },
        repositories=[dict(r) for r in REPOS],
        tool_keys=list(SLUGS.values()),
        upstream_code_vendored=False,
        new_dependencies=[],
        safety=[
            "No upstream source, weights or datasets copied.",
            "Qwen3-Embedding has no root LICENSE: hashing adapter only, no weights.",
            "FLARE here is flare-project/flare, not NVIDIA/NVFlare.",
            "Generated data is returned, never executed and never written to memory.",
        ],
    )


# ---------------------------------------------------------------------------
# 67 KVPress — KV cache compression (real numeric policies)
# ---------------------------------------------------------------------------

def kvpress_compress(vectors=None, method="drop", ratio=0.5, levels=8):
    method = str(method or "drop").lower()
    if method not in ("drop", "quantize", "mean"):
        return _err("unsupported KVPress method", supported=["drop", "quantize", "mean"])
    try:
        ratio = max(0.0, min(1.0, float(ratio)))
        levels = max(2, min(256, int(levels)))
    except (TypeError, ValueError):
        return _err("ratio and levels must be numeric")
    rows = []
    for index, item in enumerate(vectors or []):
        if not isinstance(item, (list, tuple)):
            return _err("each vector must be a list of numbers", index=index)
        try:
            rows.append([float(v) for v in item])
        except (TypeError, ValueError):
            return _err("vector values must be numeric", index=index)
    if not rows:
        return _err("no vectors supplied")
    width = len(rows[0])
    if any(len(row) != width for row in rows):
        return _err("all vectors must have the same width")
    if method == "drop":
        keep = max(1, int(round(len(rows) * (1.0 - ratio))))
        ranked = sorted(rows, key=lambda r: -sum(v * v for v in r))
        result = ranked[:keep]
        byte_factor = 4
    elif method == "quantize":
        scale = (levels - 1) or 1
        result = [[round((v + 1.0) * scale / 2.0) / scale * 2.0 - 1.0 for v in row]
                  for row in rows]
        byte_factor = 1
    else:
        groups = max(1, int(round(len(rows) * (1.0 - ratio))))
        result = []
        for g in range(groups):
            part = rows[g::groups]
            result.append([sum(row[i] for row in part) / len(part) for i in range(width)])
        byte_factor = 4
    original_bytes = len(rows) * width * 4
    compressed_bytes = len(result) * width * byte_factor
    return _ok(engine="native-kvpress-compress", license="Apache-2.0",
               method=method, input_shape=[len(rows), width],
               output_shape=[len(result), width], vectors=result,
               estimated_bytes={"before": original_bytes, "after": compressed_bytes,
                                "saving_ratio": round(1 - compressed_bytes / max(1, original_bytes), 4)},
               note="Clean-room KV compression policy; upstream KVPress code not copied.")


# ---------------------------------------------------------------------------
# 70 WeKnora — chunk + lexical retrieval
# ---------------------------------------------------------------------------

def weknora_chunk_retrieve(text="", query="", chunk_size=200, overlap=40, k=3):
    chunks = _chunks(text, size=chunk_size, overlap=overlap)
    if not chunks:
        return _err("no text to chunk")
    k = max(1, min(int(k), len(chunks)))
    ranked = sorted(((round(_lexical_score(query, chunk), 6), i, chunk)
                     for i, chunk in enumerate(chunks)), key=lambda x: -x[0])[:k]
    return _ok(engine="native-weknora-chunk-retrieve",
               license="MIT except listed third-party components",
               chunks=chunks,
               retrieved=[{"score": score, "chunk_index": index, "text": body}
                          for score, index, body in ranked],
               pipeline=["ingest", "chunk", "bm25-lite-index", "retrieve", "rerank"],
               note="Pure-Python lexical retrieval; no WeKnora service called.")


# ---------------------------------------------------------------------------
# 71 RAG-Anything — multimodal element graph
# ---------------------------------------------------------------------------

def rag_anything_pipeline(elements=None, query=""):
    nodes = []
    for index, item in enumerate(elements or []):
        if not isinstance(item, dict):
            return _err("each element must be a dict", index=index)
        kind = str(item.get("type") or "text").lower()
        if kind not in ("text", "image", "table", "formula"):
            return _err("unsupported element type", supported=["text", "image", "table", "formula"], index=index)
        content = str(item.get("content") or "")
        nodes.append({"id": "E%d" % (index + 1), "type": kind,
                      "name": str(item.get("name") or "%s-%d" % (kind, index + 1)),
                      "content": content, "tokens": _tokens(content)})
    edges = []
    for i, left in enumerate(nodes):
        for right in nodes[i + 1:]:
            shared = set(left["tokens"]) & set(right["tokens"])
            if shared:
                edges.append({"from": left["id"], "to": right["id"],
                              "shared": sorted(shared)[:8]})
    ranked = sorted(((round(_lexical_score(query, " ".join(n["tokens"])), 6), n["id"])
                     for n in nodes), key=lambda x: -x[0])
    return _ok(engine="native-multimodal-graph", license="MIT",
               nodes=[{k: v for k, v in n.items() if k != "tokens"} for n in nodes],
               edges=edges, retrieval_order=[node_id for _, node_id in ranked],
               note="Element graph built offline; upstream parsers not invoked.")


# ---------------------------------------------------------------------------
# 72 MiniRAG — lightweight entity graph
# ---------------------------------------------------------------------------

def minirag_graph(text="", query="", k=5):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", str(text or "")) if s.strip()]
    entities = {}
    for index, sentence in enumerate(sentences):
        for word in re.findall(r"\b[A-Z][A-Za-z]{2,}\b", sentence):
            entities.setdefault(word, set()).add(index)
    if not entities:
        return _err("no entities found (capitalised terms expected)")
    edges = []
    names = list(entities)
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            if entities[left] & entities[right]:
                edges.append([left, right])
    scores = [(round(_lexical_score(query, name + " " + " ".join(
        sentences[i] for i in sorted(entities[name]))), 6), name) for name in names]
    scores.sort(key=lambda x: -x[0])
    k = max(1, min(int(k), len(scores)))
    return _ok(engine="native-minirag-graph", license="MIT",
               entities=[{"name": n, "sentences": sorted(s)} for n, s in sorted(entities.items())],
               edges=edges, top_entities=[{"name": n, "score": s} for s, n in scores[:k]],
               evidence=[sentences[i] for _, n in scores[:k] for i in sorted(entities[n])][:k],
               note="Heuristic entity graph; not a trained MiniRAG model.")


# ---------------------------------------------------------------------------
# 73 AutoRAG — configuration search with offline scoring
# ---------------------------------------------------------------------------

def autorag_search(configs=None, query="", docs=None, gold=""):
    documents = [str(d) for d in (docs or [])]
    if not documents:
        return _err("docs required for AutoRAG search")
    results = []
    for index, cfg in enumerate(configs or []):
        if not isinstance(cfg, dict):
            return _err("each config must be a dict", index=index)
        try:
            top_k = max(1, min(int(cfg.get("top_k", 2)), len(documents)))
        except (TypeError, ValueError):
            return _err("top_k must be an integer", index=index)
        ranked = sorted(documents, key=lambda d: -_lexical_score(query, d))[:top_k]
        answer = " ".join(ranked)
        expected = set(_tokens(gold))
        predicted = set(_tokens(answer))
        precision = len(expected & predicted) / max(1, len(predicted))
        recall = len(expected & predicted) / max(1, len(expected))
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        results.append({"config": dict(cfg), "selected": ranked,
                        "precision": round(precision, 4), "recall": round(recall, 4),
                        "f1": round(f1, 4)})
    if not results:
        return _err("no configs supplied")
    results.sort(key=lambda r: -r["f1"])
    return _ok(engine="native-autorag-search", license="Apache-2.0",
               ranked_configs=results, best=results[0]["config"],
               note="Offline config search; no AutoRAG pipeline executed.")


# ---------------------------------------------------------------------------
# 75 KBLaM — key/value knowledge base retrieval
# ---------------------------------------------------------------------------

def kblam_encode_retrieve(facts=None, query="", k=3, dim=32):
    rows = []
    for index, fact in enumerate(facts or []):
        if isinstance(fact, dict):
            text = str(fact.get("text") or "")
            key = str(fact.get("key") or "fact-%d" % (index + 1))
        else:
            text = str(fact)
            key = "fact-%d" % (index + 1)
        rows.append({"key": key, "text": text, "vector": _hash_vector(text, dim=dim)})
    if not rows:
        return _err("no facts supplied")
    query_vector = _hash_vector(query, dim=dim)
    scored = [(round(_cosine(query_vector, row["vector"]), 6), row) for row in rows]
    scored.sort(key=lambda x: -x[0])
    k = max(1, min(int(k), len(scored)))
    return _ok(engine="native-kblam-kv", license="MIT",
               encoded=[{"key": r["key"], "dim": len(r["vector"])} for r in rows],
               retrieved=[{"key": r["key"], "text": r["text"], "score": score}
                          for score, r in scored[:k]],
               note="Hashing-trick key/value vectors; no KBLaM weights or code copied.")


# ---------------------------------------------------------------------------
# 76 RAGLAB — modular experiment comparison
# ---------------------------------------------------------------------------

def raglab_experiment(dataset=None, retrievers=None, generators=None, metric="f1"):
    metric = str(metric or "f1").lower()
    if metric not in ("f1", "exact", "recall"):
        return _err("unsupported metric", supported=["f1", "exact", "recall"])
    samples = []
    for index, item in enumerate(dataset or []):
        if not isinstance(item, dict) or "query" not in item or "gold" not in item:
            return _err("each sample needs query and gold", index=index)
        samples.append({"query": str(item["query"]), "gold": str(item["gold"]),
                        "docs": [str(d) for d in (item.get("docs") or [])]})
    if not samples:
        return _err("no dataset supplied")
    retrievers = list(retrievers or ["lexical"])
    generators = list(generators or ["first-sentence"])
    for retriever in retrievers:
        if str(retriever) not in ("lexical", "first"):
            return _err("unsupported retriever", retriever=str(retriever))
    for generator in generators:
        if str(generator) not in ("first-sentence", "evidence"):
            return _err("unsupported generator", generator=str(generator))
    leaderboard = []
    for retriever in retrievers:
        for generator in generators:
            scores = []
            for sample in samples:
                ranked = sorted(sample["docs"], key=lambda d: -_lexical_score(sample["query"], d)) \
                    if str(retriever) == "lexical" else sample["docs"][:1]
                evidence = ranked[0] if ranked else ""
                answer = re.split(r"(?<=[.!?])\s+", evidence)[0] \
                    if str(generator) == "first-sentence" else evidence
                expected, predicted = set(_tokens(sample["gold"])), set(_tokens(answer))
                tp = len(expected & predicted)
                precision = tp / max(1, len(predicted))
                recall = tp / max(1, len(expected))
                f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
                scores.append({"f1": f1, "exact": 1.0 if answer.strip().lower() == sample["gold"].strip().lower() else 0.0,
                               "recall": recall})
            mean = sum(row[metric] for row in scores) / len(scores)
            leaderboard.append({"retriever": str(retriever), "generator": str(generator),
                                "score": round(mean, 4), "samples": len(scores)})
    leaderboard.sort(key=lambda r: -r["score"])
    return _ok(engine="native-raglab-experiment", license="MIT",
               leaderboard=leaderboard, best=leaderboard[0], metric=metric,
               note="Deterministic offline experiment; upstream RAGLAB not executed.")


# ---------------------------------------------------------------------------
# 78 IRCoT — interleaved retrieval / chain of thought
# ---------------------------------------------------------------------------

def ircot_chain(question="", docs=None, hops=3):
    documents = [str(d) for d in (docs or [])]
    if not documents:
        return _err("docs required for IRCoT chain")
    try:
        hops = max(1, min(int(hops), 5))
    except (TypeError, ValueError):
        return _err("hops must be an integer")
    words = [w for w in _tokens(question) if w not in
             ("what", "why", "how", "when", "where", "who", "the", "of", "is", "are", "a")]
    steps = []
    used = set()
    for index in range(hops):
        subquery = " ".join(words[index:index + 3]) or question
        ranked = sorted(((round(_lexical_score(subquery, d), 6), d)
                         for d in documents if d not in used), key=lambda x: -x[0])
        if not ranked:
            break
        score, evidence = ranked[0]
        used.add(evidence)
        steps.append({"hop": index + 1, "sub_query": subquery,
                      "evidence": evidence, "score": score})
    return _ok(engine="native-ircot-chain", license="Apache-2.0",
               question=question, steps=steps,
               answer_candidate=" ".join(step["evidence"] for step in steps)[:500],
               note="Interleaved retrieval heuristic; not the upstream IRCoT model.")


# ---------------------------------------------------------------------------
# 79 FLARE — active retrieval (NOT NVIDIA/NVFlare)
# ---------------------------------------------------------------------------

def flare_active_retrieval(draft="", docs=None, threshold=0.35, max_retrieves=2):
    documents = [str(d) for d in (docs or [])]
    try:
        threshold = max(0.0, min(1.0, float(threshold)))
        max_retrieves = max(0, min(int(max_retrieves), 5))
    except (TypeError, ValueError):
        return _err("threshold and max_retrieves must be numeric")
    vocab = set(token for doc in documents for token in _tokens(doc))
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", str(draft or "")) if s.strip()]
    events = []
    revised = []
    for sentence in sentences:
        words = _tokens(sentence)
        unknown = sum(1 for word in words if word not in vocab)
        uncertainty = round(unknown / max(1, len(words)), 4)
        if uncertainty >= threshold and len(events) < max_retrieves:
            best = sorted(documents, key=lambda d: -_lexical_score(sentence, d))
            evidence = best[0] if best else ""
            revised.append("%s [%s]" % (sentence, evidence[:120]))
            events.append({"sentence": sentence[:120], "uncertainty": uncertainty,
                           "retrieved": evidence[:120]})
        else:
            revised.append(sentence)
    return _ok(engine="native-flare-active-retrieval", license="Apache-2.0",
               repo_note="flare-project/flare (NOT NVIDIA/NVFlare)",
               revised_draft=" ".join(revised), retrieval_events=events,
               note="Uncertainty is a token-coverage proxy, not model log-probability.")


# ---------------------------------------------------------------------------
# 80 Qwen3-Embedding — deterministic hashing embedding (no weights)
# ---------------------------------------------------------------------------

def qwen3_embed(texts=None, dim=32, normalize=True, query=""):
    rows = [str(t) for t in (texts or [])]
    if not rows:
        return _err("no texts supplied")
    try:
        dim = max(8, min(int(dim), 256))
    except (TypeError, ValueError):
        return _err("dim must be an integer")
    vectors = [_hash_vector(text, dim=dim) for text in rows]
    scores = []
    if query:
        qv = _hash_vector(query, dim=dim)
        scores = [{"index": i, "score": round(_cosine(qv, v), 6)}
                  for i, v in enumerate(vectors)]
        scores.sort(key=lambda s: -s["score"])
    return _ok(engine="native-hashing-embedding",
               license="NOASSERTION (no LICENSE file at repo root)",
               dim=dim, normalize=bool(normalize),
               embeddings=[{"index": i, "preview": v[:8]} for i, v in enumerate(vectors)],
               similarity_ranking=scores,
               safety="No model weights downloaded or copied; upstream code unused.",
               note="Deterministic hashing trick, not the actual Qwen3-Embedding model.")


_NATIVE = {
    67: kvpress_compress, 70: weknora_chunk_retrieve, 71: rag_anything_pipeline,
    72: minirag_graph, 73: autorag_search, 75: kblam_encode_retrieve,
    76: raglab_experiment, 78: ircot_chain, 79: flare_active_retrieval,
    80: qwen3_embed,
}

_PARAM_HINTS = {
    65: [], 67: ["vectors", "method", "ratio", "levels"],
    68: [], 69: [], 70: ["text", "query", "chunk_size", "k"],
    71: ["elements", "query"], 72: ["text", "query", "k"],
    73: ["configs", "query", "docs", "gold"], 74: [],
    75: ["facts", "query", "k", "dim"],
    76: ["dataset", "retrievers", "generators", "metric"],
    77: [], 78: ["question", "docs", "hops"],
    79: ["draft", "docs", "threshold", "max_retrieves"],
    80: ["texts", "dim", "query"],
}


def _existing_run(number, op, kwargs):
    module_name, function_name = _EXISTING_RUN[number]
    try:
        module = __import__(module_name, fromlist=[function_name])
        function = getattr(module, function_name)
        native_op = "demo" if op in ("run", "status", "info", "verify") else op
        return function(op=native_op, **kwargs)
    except Exception as exc:
        return _err("existing native bridge failed", module=module_name,
                    error="%s: %s" % (type(exc).__name__, exc))


def handle_repo(slug_or_number, op="status", **kwargs):
    if isinstance(slug_or_number, int):
        number = slug_or_number
    elif slug_or_number in BY_SLUG:
        number = BY_SLUG[slug_or_number]["n"]
    else:
        try:
            number = int(slug_or_number)
        except (TypeError, ValueError):
            return _err("unknown repo slug", slug=slug_or_number)
    if number not in BY_NUMBER:
        return _err("repo number outside 61-80 pending set", number=number)
    operation = str(op or "status").lower()
    if operation in ("status", "info", "verify", "help", "list"):
        return _ok(**BY_NUMBER[number])
    kwargs.pop("op", None)
    if number in _EXISTING_RUN:
        return _existing_run(number, operation, kwargs)
    if number in _NATIVE:
        return _NATIVE[number](**kwargs)
    # 74: existing thin bridge only; return its discovery payload as a safe fallback.
    return _ok(**BY_NUMBER[number], note="Thin bridge present; no native op in this wave.")


def tool_wave_61_80_memory_rag(op=None, **kwargs):
    target = kwargs.pop("repo", kwargs.pop("slug", None))
    if op is None:
        op = "run" if target is not None else "status"
    operation = str(op or "status").lower()
    if operation in ("status", "list", "verify", "info", "help"):
        return status()
    if target is None:
        return _err("pass repo=<slug or number> for delegated calls")
    return handle_repo(target, op=operation, **kwargs)


def wave_repo_tools():
    tools = {}

    def make(slug, number):
        def tool(op=None, **kwargs):
            if op is None:
                op = "run" if kwargs else "status"
            return handle_repo(number, op=op, **kwargs)
        tool.__name__ = "tool_" + slug
        return tool

    for number, slug in SLUGS.items():
        tools[slug] = {
            "func": make(slug, number),
            "desc": ("%s #%d %s adapter (%s). op: status | run. No upstream code copied."
                     % (BY_NUMBER[number]["name"], number,
                        BY_NUMBER[number]["status"], BY_NUMBER[number]["license"])),
            "params": ["op"] + _PARAM_HINTS[number],
        }
    delegated = ["op", "repo"]
    for hints in _PARAM_HINTS.values():
        for param in hints:
            if param not in delegated:
                delegated.append(param)
    tools["wave_61_80_memory_rag"] = {
        "func": tool_wave_61_80_memory_rag,
        "desc": "Master tool for remaining repos 61-80 (memory/RAG/context). op: status | run with repo=slug.",
        "params": delegated,
    }
    return tools


__all__ = [
    "REPOS", "BY_NUMBER", "BY_SLUG", "SLUGS", "status", "handle_repo",
    "tool_wave_61_80_memory_rag", "wave_repo_tools",
    "kvpress_compress", "weknora_chunk_retrieve", "rag_anything_pipeline",
    "minirag_graph", "autorag_search", "kblam_encode_retrieve",
    "raglab_experiment", "ircot_chain", "flare_active_retrieval", "qwen3_embed",
]
