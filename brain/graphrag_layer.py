"""GraphRAG Layer — native knowledge-graph RAG for OKTIMAS (#33).

Port of microsoft/graphrag (MIT) *pipeline* — chunk → extract → resolve →
community → report → local/global search — pure stdlib. Koi LLM API key, koi
network, koi vector DB zaroori nahi (par optional `llm_fn` inject ho sakta hai).

Pipeline (upstream parity)
--------------------------
1. **Chunking** — char-budget chunks with sentence-boundary respect + overlap.
2. **Extraction** — entities (proper-noun sequences, acronyms, quoted names,
   snake_case identifiers, typed by suffix/patterns) + relations (verb-pattern
   rules: IS_A, USES, DEPENDS_ON, WORKS_AT, PART_OF, FOUNDED, CREATED, OWNS,
   ACQUIRED, COMPETES_WITH, INTEGRATES_WITH, RUNS_ON) + co-occurrence
   RELATED_TO fallback. `llm_fn(prompt) -> JSON` inject karo to real LLM
   extraction chalega; parse fail ho to heuristics par gir jata hai.
3. **Entity resolution** — canonical key (casefold, accents, articles, naive
   plural) + token-Jaccard merge → aliases.
4. **Communities** — label propagation per level + graph coarsening
   (Louvain-style hierarchy, `levels=2` default), deterministic ordering.
5. **Community reports** — title (top entities), extractive summary (central
   sentences), size, rank/rating, member chunks.
6. **Local search** — entity match (canon/alias/substring/fuzzy) → 1-hop chunk
   expansion → chunk & sentence ranking with citations.
7. **Global search** — map-reduce over community reports (map: best sentence
   per report, reduce: score-ordered dedupe with citations).
8. **Hybrid search** — local + global merge (GraphRAG DRIFT ka sasta analog).

Extras: `evaluate_retrieval()` (entity recall, MRR, answer hit-rate), JSON
persistence, stats, hash-chained redacted audit, `tool_graphrag` + router.

Honest limits
-------------
* Extraction **rule-based** hai (koi LLM NER nahi) — implicit relations jo verb
  patterns mein na aayein wo miss ho sakti hain; `llm_fn` se theek hota hai.
* Community detection label propagation + coarsening hai, **Leiden nahi** —
  quality alag ho sakti hai (deterministic, fast).
* Summaries **extractive** hain (abstractive LLM summaries nahi).
* Global search community reports par chalta hai, poore corpus par nahi.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
LICENSE = "MIT (microsoft/graphrag)"
MAX_INPUT_CHARS = 400_000
DEFAULT_CHUNK = 700
DEFAULT_OVERLAP = 120
DEFAULT_LEVELS = 2

def _graph_path() -> Path:
    """Runtime env override (import-time lock nahi)."""
    return Path(os.environ.get("OKTIMAS_GRAPHRAG_GRAPH")
                or (Path("brain") / "graphrag_graph.json"))


def _state_path() -> Path:
    return Path(os.environ.get("OKTIMAS_GRAPHRAG_STATE")
                or (Path("brain") / "graphrag_state.json"))


def _audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_GRAPHRAG_AUDIT")
                or (Path("brain") / "graphrag_audit.jsonl"))

_LOCK = threading.RLock()
_STATS: Dict[str, int] = {"runs": 0, "docs": 0, "chunks": 0, "entities": 0,
                          "relations": 0, "queries": 0}
_AUDIT = {"prev": "0" * 64}

try:                                     # reuse the embeddings layer's text utils
    from brain.sentence_transformers_layer import (normalize_text,
                                                    tokenize_words)
except Exception:                        # noqa: BLE001 — standalone fallback
    import unicodedata

    def normalize_text(text: Any) -> str:              # type: ignore[misc]
        raw = unicodedata.normalize("NFKC", str(text or ""))[:MAX_INPUT_CHARS]
        raw = "".join(c for c in unicodedata.normalize("NFKD", raw.casefold())
                      if not unicodedata.combining(c))
        return re.sub(r"\s+", " ", raw).strip()

    def tokenize_words(text: Any) -> List[str]:        # type: ignore[misc]
        return re.findall(r"[^\W_]+(?:['\u2019][^\W_]+)?", normalize_text(text),
                          re.UNICODE)

STOPWORDS = frozenset("""
a an the and or but if then than that this these those of in on at to for from
by with without into over under about as is are was were be been being am do
does did doing have has had having i you he she it we they me him her us them my
your his its our their not no yes so very can could should would may might must
will just also more most much many some any each every all both few other such
there here what which who whom whose when where why how while because however
neither either nor per via
""".split())

_REL_PATTERNS: List[Tuple[str, str]] = [
    ("is part of", "PART_OF"), ("are part of", "PART_OF"),
    ("is a", "IS_A"), ("is an", "IS_A"), ("are a", "IS_A"), ("are an", "IS_A"),
    ("depends on", "DEPENDS_ON"), ("relies on", "DEPENDS_ON"),
    ("integrates with", "INTEGRATES_WITH"), ("works with", "WORKS_WITH"),
    ("competes with", "COMPETES_WITH"),
    ("works at", "WORKS_AT"), ("works for", "WORKS_AT"), ("joined", "WORKS_AT"),
    ("runs on", "RUNS_ON"), ("built on", "RUNS_ON"),
    ("uses", "USES"), ("use", "USES"), ("using", "USES"),
    ("founded", "FOUNDED"), ("co-founded", "FOUNDED"),
    ("created", "CREATED"), ("built", "CREATED"), ("developed", "CREATED"),
    ("owns", "OWNS"), ("acquired", "ACQUIRED"),
]

_ORG_SUFFIX = ("inc", "corp", "ltd", "llc", "gmbh", "foundation", "labs",
               "university", "institute", "company", "team")
_GEO_SUFFIX = ("city", "river", "mountain", "lake", "country", "island",
               "valley", "desert", "ocean", "sea")

_CAP_SEQ = re.compile(r"\b([A-Z][\w'’-]{1,30}"
                      r"(?:\s+(?:of|the|and|for|de|von)\s+[A-Z][\w'’-]{1,30}"
                      r"|\s+[A-Z][\w'’-]{1,30}){0,3})")
_ACRONYM = re.compile(r"\b([A-Z]{2,6})\b")
_QUOTED = re.compile(r"[\"“”']([^\"“”'\n]{2,40})[\"“”']")
_SNAKE = re.compile(r"\b([a-z][a-z0-9]*(?:_[a-z0-9]+){1,4})\b")
_CONCEPT = re.compile(r"\b(?:is|are)\s+(?:a|an)\s+"
                      r"([a-z][a-z0-9-]*(?:\s+[a-z][a-z0-9-]*){0,2})")
_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"“'])")


# ---------------------------------------------------------------------------
# Chunking
# ---------------------------------------------------------------------------

def chunk_text(text: str, size: int = DEFAULT_CHUNK,
               overlap: int = DEFAULT_OVERLAP) -> List[Dict[str, Any]]:
    """Char-budget chunks, sentence boundaries par cut, overlap ke saath."""
    raw = str(text or "")[:MAX_INPUT_CHARS].strip()
    if not raw:
        return []
    size = max(80, int(size))
    overlap = max(0, min(int(overlap), size // 2))
    sentences: List[str] = []
    for sent in _SENT_SPLIT.split(raw):
        sent = sent.strip()
        if not sent:
            continue
        while len(sent) > size:                 # bahut lambi sentence hard-split
            sentences.append(sent[:size])
            sent = sent[size:]
        if sent:
            sentences.append(sent)
    if not sentences:
        sentences = [raw[:size]]
    chunks: List[Dict[str, Any]] = []
    buf: List[str] = []
    buf_len = 0
    start = 0
    cursor = 0

    def emit(end: int) -> None:
        nonlocal buf, buf_len, start
        body = " ".join(buf).strip()
        if body:
            chunks.append({"id": f"ch_{len(chunks):04d}", "text": body,
                           "start": start, "end": end, "n": len(body)})
        keep: List[str] = []
        acc = 0
        if overlap:
            for prev in reversed(buf):
                if acc + len(prev) + 1 > overlap:
                    break
                keep.insert(0, prev)
                acc += len(prev) + 1
        buf, buf_len = keep, acc
        start = max(end - acc, 0)

    for sent in sentences:
        if buf and buf_len + len(sent) + 1 > size:
            emit(cursor)
        if not buf:
            start = cursor
        buf.append(sent)
        buf_len += len(sent) + 1
        cursor += len(sent) + 1
    emit(cursor)
    for i, ch in enumerate(chunks):
        ch["id"] = f"ch_{i:04d}"
    return chunks


# ---------------------------------------------------------------------------
# Extraction
# ---------------------------------------------------------------------------

def _clean_entity(name: str) -> str:
    out = re.sub(r"\s+", " ", str(name or "")).strip(" .,;:!?\"'“”()[]")
    return out[:80]


def _is_candidate(name: str, sentence_start: bool) -> bool:
    n = _clean_entity(name)
    if len(n) < 2 or n.isdigit():
        return False
    low = n.casefold()
    if low in STOPWORDS:
        return False
    if sentence_start and len(n.split()) == 1 and low in {"this", "that", "it",
                                                         "they", "we", "he", "she"}:
        return False
    return True


def guess_type(name: str) -> str:
    low = name.casefold()
    if name.isupper() and 2 <= len(name) <= 6:
        return "ACRONYM"
    if any(low.endswith(s) for s in _ORG_SUFFIX):
        return "ORGANIZATION"
    if any(low.endswith(s) for s in _GEO_SUFFIX):
        return "GEO"
    if "_" in name:
        return "IDENTIFIER"
    if re.fullmatch(r"[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+", name):
        return "PERSON"
    return "CONCEPT"


def extract_entities(text: str) -> List[Tuple[str, str, int]]:
    """(name, type, position) — rule-based candidates."""
    found: List[Tuple[str, str, int]] = []
    seen = set()

    def add(name: str, pos: int, etype: Optional[str] = None) -> None:
        clean = _clean_entity(name)
        if not _is_candidate(clean, False):
            return
        key = clean.casefold()
        if key in seen:
            return
        seen.add(key)
        found.append((clean, etype or guess_type(clean), pos))

    for match in _CAP_SEQ.finditer(text):
        add(match.group(1), match.start())
    for match in _ACRONYM.finditer(text):
        add(match.group(1), match.start())
    for match in _QUOTED.finditer(text):
        add(match.group(1), match.start())
    for match in _SNAKE.finditer(text):
        add(match.group(1), match.start(), "IDENTIFIER")
    for match in _CONCEPT.finditer(text):       # "X is a <lowercase concept>"
        add(match.group(1), match.start(1), "CONCEPT")
    found.sort(key=lambda e: e[2])
    return found


def extract_relations(text: str, entities: Sequence[Tuple[str, str, int]]
                      ) -> List[Dict[str, Any]]:
    """Verb-pattern relations + RELATED_TO co-occurrence fallback."""
    sent_bounds = []
    cursor = 0
    for sent in _SENT_SPLIT.split(text):
        idx = text.find(sent, cursor)
        if idx < 0:
            idx = cursor
        sent_bounds.append((idx, idx + len(sent), sent))
        cursor = idx + len(sent)
    out: List[Dict[str, Any]] = []
    for s_start, s_end, sentence in sent_bounds or [(0, len(text), text)]:
        inside = [e for e in entities if s_start <= e[2] < s_end]
        if len(inside) < 2:
            continue
        low = sentence.casefold()
        for i in range(len(inside) - 1):
            for j in range(i + 1, min(i + 4, len(inside))):
                a, b = inside[i][0], inside[j][0]
                if a.casefold() == b.casefold():
                    continue
                seg_start = inside[i][2] - s_start
                seg_end = max(inside[j][2] - s_start, seg_start)
                between = low[seg_start:seg_end + 40]
                label = None
                for pattern, rel in _REL_PATTERNS:
                    if pattern in between:
                        label = rel
                        break
                out.append({"src": a, "dst": b,
                            "label": label or "RELATED_TO",
                            "weight": 1.0 if label else 0.5,
                            "evidence": sentence[:220]})
    return out


def _llm_extract(llm_fn: Callable[[str], str], chunk: str
                 ) -> Optional[Tuple[List[Tuple[str, str, int]], List[Dict[str, Any]]]]:
    """Optional real-LLM extraction (JSON); fail par None → heuristics."""
    prompt = ("Extract entities and relations as JSON: "
              '{"entities":[{"name":str,"type":str}],'
              '"relations":[{"src":str,"dst":str,"label":str}]}\n\n' + chunk[:6000])
    try:
        raw = llm_fn(prompt)
        data = json.loads(raw) if isinstance(raw, str) else raw
        ents = [(_clean_entity(e["name"]), str(e.get("type") or guess_type(e["name"])), 0)
                for e in data.get("entities", []) if e.get("name")]
        rels = [{"src": _clean_entity(r["src"]), "dst": _clean_entity(r["dst"]),
                 "label": re.sub(r"[^A-Z_]", "_", str(r.get("label") or "RELATED_TO").upper()),
                 "weight": 1.0, "evidence": chunk[:180]}
                for r in data.get("relations", []) if r.get("src") and r.get("dst")]
        if ents:
            return ents, rels
    except Exception:                                   # noqa: BLE001
        return None
    return None


# ---------------------------------------------------------------------------
# Entity resolution
# ---------------------------------------------------------------------------

def canon_key(name: str) -> str:
    s = normalize_text(name)
    s = re.sub(r"[^\w\s-]", " ", s)
    s = re.sub(r"\b(the|a|an)\b", " ", s)
    words = []
    for w in s.split():
        if (len(w) > 4 and w.endswith("s")
                and not w.endswith(("ss", "us", "is", "as"))):
            w = w[:-1]
        words.append(w)
    return " ".join(words).strip()


def _jaccard(a: str, b: str) -> float:
    sa, sb = set(a.split()), set(b.split())
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / float(len(sa | sb))


class EntityResolver:
    """Canonical key + token-Jaccard alias merging (deterministic)."""

    def __init__(self) -> None:
        self.alias: Dict[str, str] = {}       # canon -> canonical canon
        self.display: Dict[str, str] = {}     # canon -> best display name

    def resolve(self, names: Iterable[str]) -> str:
        raw = [str(n) for n in names if canon_key(n)]
        counts: Dict[str, Dict[str, int]] = {}
        for name in raw:
            key = canon_key(name)
            bucket = counts.setdefault(key, {})
            surface = _clean_entity(name) or key
            bucket[surface] = bucket.get(surface, 0) + 1
        keys = sorted(counts)
        for key in keys:
            if key not in self.alias:
                self.alias[key] = key
            surfaces = sorted(counts[key].items(), key=lambda kv: (-kv[1], kv[0]))
            self.display.setdefault(key, surfaces[0][0] if surfaces else key)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                ra, rb = self.alias[a], self.alias[b]
                if ra == rb:
                    continue
                if _jaccard(ra, rb) >= 0.85 or ra in rb.split() or rb in ra.split():
                    target = min(ra, rb)
                    keep_display = self.display.get(target) or self.display.get(
                        ra if target == rb else rb) or target
                    for key, val in list(self.alias.items()):
                        if val in (ra, rb):
                            self.alias[key] = target
                    self.display[target] = keep_display
        return self.alias.get(canon_key(names[0]) if names else "", "")

    def canonical(self, name: str) -> str:
        key = canon_key(name)
        return self.alias.get(key, key)


# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

def _eid(canon: str) -> str:
    return "e_" + hashlib.sha1(canon.encode("utf-8")).hexdigest()[:10]


class GraphRAG:
    """Knowledge graph + communities + local/global retrieval."""

    def __init__(self) -> None:
        self.chunks: List[Dict[str, Any]] = []
        self.entities: Dict[str, Dict[str, Any]] = {}
        self.relations: Dict[str, Dict[str, Any]] = {}
        self.communities: Dict[str, Dict[str, Any]] = {}
        self.resolver = EntityResolver()
        self._adj: Dict[str, Dict[str, float]] = {}
        self.docs = 0

    # -- ingest ----------------------------------------------------------
    def ingest(self, texts: Iterable[str], doc_ids: Optional[Sequence[str]] = None,
               chunk_size: int = DEFAULT_CHUNK, overlap: int = DEFAULT_OVERLAP,
               llm_fn: Optional[Callable[[str], str]] = None) -> Dict[str, Any]:
        docs = [str(t or "") for t in texts]
        ids = list(doc_ids or [f"doc{i}" for i in range(len(docs))])
        added_chunks = 0
        entity_names: List[str] = []
        for doc_id, text in zip(ids, docs):
            for ch in chunk_text(text, chunk_size, overlap):
                ch["doc"] = doc_id
                ch["id"] = f"ch_{len(self.chunks):04d}"
                pairs = _llm_extract(llm_fn, ch["text"]) if llm_fn else None
                if pairs:
                    ents, rels = pairs
                    # LLM entities ke positions 0 hain → text search se theek karo
                    fixed = []
                    low = ch["text"].casefold()
                    for name, etype, _ in ents:
                        pos = low.find(name.casefold())
                        fixed.append((name, etype, max(0, pos)))
                    ents = fixed
                else:
                    ents = extract_entities(ch["text"])
                    rels = extract_relations(ch["text"], ents)
                ch["entities"] = sorted({e[0] for e in ents})
                ch["relations"] = rels
                self.chunks.append(ch)
                added_chunks += 1
                entity_names.extend(ch["entities"])
        self.docs += len(docs)
        self.resolver.resolve(entity_names)
        self._rebuild()
        _bump("docs", len(docs))
        _bump("chunks", added_chunks)
        _bump("entities", len(self.entities))
        _bump("relations", len(self.relations))
        _audit("ingest", docs=len(docs), chunks=added_chunks,
               entities=len(self.entities), relations=len(self.relations))
        return {"ok": True, "docs": len(docs), "chunks": added_chunks,
                "entities": len(self.entities), "relations": len(self.relations)}

    def _rebuild(self) -> None:
        """Chunks se canonical entity/relation tables banao."""
        self.entities, self.relations = {}, {}
        by_canon: Dict[str, Dict[str, Any]] = {}
        known: set = set()
        for ch in self.chunks:
            chunk_ent_ids = set()
            for raw_name in ch.get("entities", []):
                canon = self.resolver.canonical(raw_name)
                if not canon:
                    continue
                eid = _eid(canon)
                node = by_canon.get(canon)
                if node is None:
                    node = {"id": eid, "name": self.resolver.display.get(canon, raw_name),
                            "type": guess_type(raw_name), "aliases": set(),
                            "chunks": set(), "mentions": 0}
                    by_canon[canon] = node
                    known.add(eid)
                node["aliases"].add(raw_name)
                node["mentions"] += 1
                node["chunks"].add(ch["id"])
                chunk_ent_ids.add(eid)
            ch["entity_ids"] = sorted(chunk_ent_ids)
            for rel in ch.get("relations", []):
                src = _eid(self.resolver.canonical(rel["src"]))
                dst = _eid(self.resolver.canonical(rel["dst"]))
                if src == dst or src not in known or dst not in known:
                    continue
                label = rel.get("label") or "RELATED_TO"
                rid = "r_" + hashlib.sha1(f"{src}|{label}|{dst}".encode()).hexdigest()[:10]
                item = self.relations.get(rid)
                if item is None:
                    item = {"id": rid, "src": src, "dst": dst, "label": label,
                            "weight": 0.0, "chunks": set(), "evidence": rel.get("evidence", "")}
                    self.relations[rid] = item
                item["weight"] += float(rel.get("weight") or 0.5)
                item["chunks"].add(ch["id"])
        self.entities = {}
        for canon, node in by_canon.items():
            node["aliases"] = sorted(node["aliases"])
            node["chunks"] = sorted(node["chunks"])
            self.entities[node["id"]] = node
        for item in self.relations.values():
            item["chunks"] = sorted(item["chunks"])
            item["weight"] = round(item["weight"], 4)
        self._build_adjacency()

    def _build_adjacency(self) -> None:
        self._adj = {eid: {} for eid in self.entities}
        for rel in self.relations.values():
            a, b, w = rel["src"], rel["dst"], max(0.1, rel["weight"])
            if a in self._adj and b in self._adj:
                self._adj[a][b] = self._adj[a].get(b, 0.0) + w
                self._adj[b][a] = self._adj[b].get(a, 0.0) + w
        for eid, node in self.entities.items():
            node["degree"] = len(self._adj.get(eid, {}))

    # -- communities -----------------------------------------------------
    def detect_communities(self, levels: int = DEFAULT_LEVELS) -> Dict[str, Any]:
        """Level-0 label propagation + coarsening hierarchy (Leiden-style)."""
        self.communities = {}
        if not self.entities:
            return {"communities": 0, "levels": 0}
        cur_adj = {eid: dict(nbrs) for eid, nbrs in self._adj.items()}
        super_members: Dict[str, List[str]] = {eid: [eid] for eid in cur_adj}
        level_cids: Dict[int, Dict[str, str]] = {}
        built = 0
        for level in range(max(1, int(levels))):
            if not cur_adj:
                break
            labels = _label_propagation(cur_adj)
            groups: Dict[str, List[str]] = {}
            for node, lab in labels.items():
                groups.setdefault(lab, []).append(node)
            level_cids[level] = {}
            for lab in sorted(groups):
                nodes = sorted(groups[lab])
                ents = sorted({e for node in nodes
                               for e in super_members.get(node, [node])})
                cid = f"c{level}_{lab[:10]}"
                level_cids[level][lab] = cid
                chunks = sorted({c for eid in ents
                                 for c in self.entities.get(eid, {}).get("chunks", [])})
                self.communities[cid] = {"id": cid, "level": level,
                                         "members": ents, "chunks": chunks,
                                         "parent": None, "size": len(ents),
                                         "nodes": nodes}
                super_members[lab] = ents
                super_members[cid] = ents
            if level > 0:
                for lab, cid in level_cids[level - 1].items():
                    parent = level_cids[level].get(labels.get(lab, ""))
                    if parent:
                        self.communities[cid]["parent"] = parent
            cur_adj = _coarsen(cur_adj, labels)
            built = level + 1
        self._write_reports()
        return {"communities": len(self.communities), "levels": built}

    def _write_reports(self) -> None:
        for cid, comm in self.communities.items():
            comm["title"] = _community_title(self, comm)
            comm["summary"], comm["sentences"] = _community_summary(self, comm)
            comm["rank"] = min(10, 1 + comm["size"] // 2)
            comm["rating"] = ("major hub" if comm["size"] >= 5 else
                              "connected group" if comm["size"] >= 3 else "small cluster")

    # -- queries ---------------------------------------------------------
    def match_entities(self, query: str, limit: int = 6) -> List[Dict[str, Any]]:
        q_tokens = {t for t in tokenize_words(query) if t not in STOPWORDS}
        q_canon = canon_key(query)
        scored: List[Tuple[float, str]] = []
        for eid, node in self.entities.items():
            best = 0.0
            if q_canon and q_canon == canon_key(node["name"]):
                best = 1.0
            for alias in [node["name"], *node["aliases"]]:
                ac = canon_key(alias)
                if not ac:
                    continue
                if re.search(rf"\b{re.escape(ac)}\b", q_canon):
                    best = max(best, 0.95)
                toks = ac.split()
                if toks:
                    hits = sum(1 for t in toks if t in q_tokens)
                    best = max(best, hits / float(len(toks)) * 0.8)
            if best > 0:
                scored.append((round(best, 4), eid))
        # lexical channel: query se match karne wale chunks ke entities
        by_id = {c["id"]: c for c in self.chunks}
        lexical: Dict[str, float] = {}
        for chunk in by_id.values():
            toks = {t for t in tokenize_words(chunk["text"]) if t not in STOPWORDS}
            cov = len(q_tokens & toks) / float(len(q_tokens) or 1)
            if cov <= 0:
                continue
            for eid in chunk.get("entity_ids", []):
                lexical[eid] = max(lexical.get(eid, 0.0), 0.5 * cov)
        seen_ids = {eid for _, eid in scored}
        for eid, score in lexical.items():
            if eid in seen_ids:
                for i, (old, sid) in enumerate(scored):
                    if sid == eid and score > old:
                        scored[i] = (round(score, 4), eid)
            else:
                scored.append((round(score, 4), eid))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [{"id": eid, "name": self.entities[eid]["name"], "score": score,
                 "type": self.entities[eid]["type"]}
                for score, eid in scored[:limit]]

    def local_search(self, query: str, k: int = 5) -> Dict[str, Any]:
        _bump("queries")
        matched = self.match_entities(query)
        hop = {m["id"]: self._adj.get(m["id"], {}) for m in matched}
        chunk_scores: Dict[str, float] = {}
        q_tokens = {t for t in tokenize_words(query) if t not in STOPWORDS}
        for m in matched:
            for cid in self.entities[m["id"]]["chunks"]:
                chunk_scores[cid] = max(chunk_scores.get(cid, 0.0), m["score"])
            for nb, weight in hop.get(m["id"], {}).items():
                for cid in self.entities[nb]["chunks"]:
                    chunk_scores[cid] = max(chunk_scores.get(cid, 0.0),
                                            m["score"] * 0.45 * min(1.0, weight / 3.0))
        ranked: List[Dict[str, Any]] = []
        by_id = {c["id"]: c for c in self.chunks}
        for cid, base in chunk_scores.items():
            chunk = by_id.get(cid)
            if chunk is None:
                continue
            toks = set(tokenize_words(chunk["text"]))
            coverage = len(q_tokens & toks) / float(len(q_tokens) or 1)
            ranked.append({"id": cid, "doc": chunk.get("doc"),
                           "score": round(0.55 * base + 0.45 * coverage, 4),
                           "text": chunk["text"][:400]})
        ranked.sort(key=lambda r: (-r["score"], r["id"]))
        top = ranked[:max(1, int(k))]
        sentences = _rank_sentences([c["text"] for c in
                                     [by_id[r["id"]] for r in top]], q_tokens, limit=k)
        _audit("local_search", entities=len(matched), chunks=len(top))
        return {"mode": "local", "query": query, "entities": matched,
                "chunks": top, "sentences": sentences,
                "answer": " ".join(sentences),
                "citations": [r["id"] for r in top]}

    def global_search(self, query: str, k: int = 4) -> Dict[str, Any]:
        _bump("queries")
        q_tokens = [t for t in tokenize_words(query) if t not in STOPWORDS]
        scored: List[Tuple[float, str]] = []
        for cid, comm in self.communities.items():
            text = " ".join([comm.get("title", ""), comm.get("summary", ""),
                             " ".join(self.entities[e]["name"] for e in comm["members"])])
            toks = set(tokenize_words(text))
            if not toks:
                continue
            hits = sum(1.0 for t in q_tokens if t in toks)
            score = hits / (math.sqrt(len(toks)) or 1.0) + 0.02 * comm.get("rank", 1)
            if hits:
                scored.append((round(score, 5), cid))
        scored.sort(key=lambda x: (-x[0], x[1]))
        picked = scored[:max(1, int(k))]
        reports = []
        for score, cid in picked:
            comm = self.communities[cid]
            best = _rank_sentences([comm.get("summary", "")], set(q_tokens), limit=1)
            reports.append({"id": cid, "title": comm.get("title"),
                            "score": score, "rank": comm.get("rank"),
                            "members": [self.entities[e]["name"] for e in comm["members"][:6]],
                            "sentence": best[0] if best else comm.get("summary", "")[:200]})
        answer = " ".join(f"[{r['id']}] {r['sentence']}" for r in reports)
        _audit("global_search", reports=len(reports))
        return {"mode": "global", "query": query, "reports": reports,
                "answer": answer, "citations": [r["id"] for r in reports]}

    def hybrid_search(self, query: str, k: int = 4) -> Dict[str, Any]:
        local = self.local_search(query, k=k)
        glob = self.global_search(query, k=max(1, k // 2))
        answer = (local["answer"] + " " + glob["answer"]).strip()
        _audit("hybrid_search", chunks=len(local["chunks"]),
               reports=len(glob["reports"]))
        return {"mode": "hybrid", "query": query, "local": local, "global": glob,
                "answer": answer,
                "citations": local["citations"] + glob["citations"]}

    # -- introspection ---------------------------------------------------
    def neighbors(self, name: str, limit: int = 10) -> List[Dict[str, Any]]:
        hits = self.match_entities(name, limit=1)
        if not hits:
            return []
        eid = hits[0]["id"]
        rows = []
        for nb, weight in sorted(self._adj.get(eid, {}).items(),
                                 key=lambda x: (-x[1], x[0]))[:limit]:
            rows.append({"id": nb, "name": self.entities[nb]["name"],
                         "type": self.entities[nb]["type"], "weight": round(weight, 3)})
        return rows

    def graph_view(self, limit: int = 200) -> Dict[str, Any]:
        nodes = [{"id": e["id"], "name": e["name"], "type": e["type"],
                  "degree": e["degree"], "chunks": len(e["chunks"])}
                 for e in sorted(self.entities.values(),
                                 key=lambda x: (-x["degree"], x["name"]))[:limit]]
        edges = [{"src": r["src"], "dst": r["dst"], "label": r["label"],
                  "weight": r["weight"]}
                 for r in list(self.relations.values())[:limit]]
        return {"nodes": nodes, "edges": edges}

    def stats(self) -> Dict[str, Any]:
        by_type: Dict[str, int] = {}
        for node in self.entities.values():
            by_type[node["type"]] = by_type.get(node["type"], 0) + 1
        return {"docs": self.docs, "chunks": len(self.chunks),
                "entities": len(self.entities), "relations": len(self.relations),
                "communities": len(self.communities), "types": by_type,
                "avg_degree": round(
                    sum(n["degree"] for n in self.entities.values()) /
                    (len(self.entities) or 1), 3)}

    # -- persistence -----------------------------------------------------
    def to_dict(self) -> Dict[str, Any]:
        return {"version": VERSION, "docs": self.docs, "chunks": self.chunks,
                "entities": self.entities, "relations": self.relations,
                "communities": self.communities,
                "resolver": {"alias": self.resolver.alias,
                             "display": self.resolver.display}}

    def save(self, path: Optional[str] = None) -> str:
        target = Path(path) if path else _graph_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(str(target) + ".tmp")
        tmp.write_text(json.dumps(self.to_dict(), ensure_ascii=False),
                       encoding="utf-8")
        tmp.replace(target)
        return str(target)

    @classmethod
    def load(cls, path: Optional[str] = None) -> "GraphRAG":
        payload = json.loads((Path(path) if path else _graph_path())
                             .read_text(encoding="utf-8"))
        g = cls()
        g.docs = int(payload.get("docs") or 0)
        g.chunks = payload.get("chunks") or []
        g.entities = payload.get("entities") or {}
        g.relations = payload.get("relations") or {}
        g.communities = payload.get("communities") or {}
        res = payload.get("resolver") or {}
        g.resolver.alias = res.get("alias") or {}
        g.resolver.display = res.get("display") or {}
        g._build_adjacency()
        return g


# ---------------------------------------------------------------------------
# Community algorithms
# ---------------------------------------------------------------------------

def _label_propagation(adj: Dict[str, Dict[str, float]],
                       seed: Optional[Dict[str, str]] = None,
                       iterations: int = 12) -> Dict[str, str]:
    """Deterministic weighted label propagation."""
    labels = {node: (seed[node] if seed and node in seed else node)
              for node in adj}
    for _ in range(iterations):
        changed = False
        for node in sorted(adj):
            counts: Dict[str, float] = {}
            for nb, weight in adj[node].items():
                counts[labels[nb]] = counts.get(labels[nb], 0.0) + weight
            if not counts:
                continue
            best_label, best_weight = None, -1.0
            for lab, weight in sorted(counts.items()):
                if weight > best_weight + 1e-12:
                    best_label, best_weight = lab, weight
            if best_label != labels[node]:
                labels[node] = best_label
                changed = True
        if not changed:
            break
    return labels


def _coarsen(adj: Dict[str, Dict[str, float]], labels: Dict[str, str]
             ) -> Dict[str, Dict[str, float]]:
    """Supernode graph (community-level) for the next hierarchy level."""
    coarse: Dict[str, Dict[str, float]] = {}
    for node, nbrs in adj.items():
        a = labels.get(node, node)
        coarse.setdefault(a, {})
        for nb, weight in nbrs.items():
            b = labels.get(nb, nb)
            if a == b:
                continue
            coarse[a][b] = coarse[a].get(b, 0.0) + weight
    return coarse


def _community_title(graph: GraphRAG, comm: Dict[str, Any]) -> str:
    rows = [(graph.entities[e]["degree"], graph.entities[e]["name"])
            for e in comm["members"] if e in graph.entities]
    rows.sort(key=lambda r: (-r[0], r[1]))
    top = [name for _, name in rows[:3]]
    return " · ".join(top) if top else comm["id"]


def _community_summary(graph: GraphRAG, comm: Dict[str, Any],
                       max_sentences: int = 3) -> Tuple[str, List[str]]:
    member_ids = set(comm["members"])
    names = {graph.entities[e]["name"].casefold() for e in member_ids}
    scored: List[Tuple[float, str]] = []
    by_id = {c["id"]: c for c in graph.chunks}
    for cid in comm["chunks"][:60]:
        chunk = by_id.get(cid)
        if not chunk:
            continue
        for sent in _SENT_SPLIT.split(chunk["text"]):
            s = sent.strip()
            if len(s) < 25:
                continue
            low = s.casefold()
            hits = sum(1 for n in names if n and n in low)
            if not hits:
                continue
            score = hits * 2.0 + min(len(s), 220) / 400.0
            scored.append((round(score, 4), s[:300]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picked: List[str] = []
    seen = set()
    for _, sent in scored:
        key = sent.casefold()[:60]
        if key in seen:
            continue
        seen.add(key)
        picked.append(sent)
        if len(picked) >= max_sentences:
            break
    return " ".join(picked), picked


def _rank_sentences(texts: Sequence[str], q_tokens: set, limit: int = 5
                    ) -> List[str]:
    scored: List[Tuple[float, int, str]] = []
    total = 0.0
    for ti, text in enumerate(texts):
        for sent in _SENT_SPLIT.split(str(text)):
            s = sent.strip()
            if not s:
                continue
            toks = set(tokenize_words(s))
            hits = len(q_tokens & toks)
            score = hits / (math.sqrt(len(toks)) or 1.0)
            total += score
            scored.append((round(score, 5), ti, s[:300]))
    scored.sort(key=lambda x: (-x[0], x[1], x[2]))
    return [s for score, _, s in scored[:limit] if score > 0] or [scored[0][2]] if scored else []


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------

def evaluate_retrieval(graph: GraphRAG, cases: Sequence[Dict[str, Any]]
                       ) -> Dict[str, Any]:
    """cases: [{"query":..., "expected_entities":[...], "expected_terms":[...]}]"""
    ent_hits = ent_total = 0
    term_hits = 0
    mrr_sum = 0.0
    rows = []
    for case in cases:
        query = case.get("query", "")
        expected = [canon_key(e) for e in case.get("expected_entities", [])]
        terms = [t.casefold() for t in case.get("expected_terms", [])]
        found = [canon_key(m["name"]) for m in graph.local_search(query, k=6)["entities"]]
        hits = [e for e in expected if any(e == f or e in f or f in e for f in found)]
        ent_hits += len(hits)
        ent_total += len(expected)
        result = graph.hybrid_search(query, k=4)
        answer = result["answer"].casefold()
        term_ok = all(t in answer for t in terms) if terms else bool(answer)
        term_hits += 1 if term_ok else 0
        rank = 0
        for i, cid in enumerate(result["citations"], 1):
            chunk = next((c for c in graph.chunks if c["id"] == cid), None)
            if chunk and any(t in chunk["text"].casefold() for t in terms):
                rank = i
                break
        mrr_sum += 1.0 / rank if rank else 0.0
        rows.append({"query": query, "entity_recall": round(len(hits) / (len(expected) or 1), 3),
                     "answer_hit": term_ok, "first_hit_rank": rank})
    n = len(cases) or 1
    return {"cases": len(cases),
            "entity_recall": round(ent_hits / (ent_total or 1), 4),
            "answer_hit_rate": round(term_hits / n, 4),
            "mrr": round(mrr_sum / n, 4),
            "detail": rows}


# ---------------------------------------------------------------------------
# Stats + audit
# ---------------------------------------------------------------------------

def _bump(field: str, amount: int = 1) -> None:
    with _LOCK:
        _STATS[field] = _STATS.get(field, 0) + int(amount)


def stats_view() -> Dict[str, Any]:
    stored: Dict[str, Any] = {}
    try:
        stored = json.loads(_state_path().read_text(encoding="utf-8"))
    except Exception:                                   # noqa: BLE001
        stored = {}
    merged = {k: max(int(stored.get(k, 0) or 0), int(_STATS.get(k, 0) or 0))
              for k in _STATS}
    return {"version": VERSION, **merged, "graph_path": str(_graph_path())}


def reset_stats() -> Dict[str, Any]:
    with _LOCK:
        for key in list(_STATS):
            _STATS[key] = 0
    try:
        _state_path().unlink()
    except Exception:                                   # noqa: BLE001
        pass
    return {"ok": True}


def _persist_stats() -> None:
    try:
        target = _state_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(stats_view(), indent=1), encoding="utf-8")
    except Exception:                                   # noqa: BLE001
        pass


def _audit(event: str, **fields: Any) -> None:
    try:
        safe: Dict[str, Any] = {}
        for key, value in fields.items():
            if key in ("text", "query", "content"):
                safe[key] = f"<redacted:{len(str(value))}>"
            else:
                safe[key] = value
        with _LOCK:                     # prev read + write ek hi critical section
            prev = _AUDIT.get("prev") or "0" * 64
            rec = {"ts": int(time.time()), "event": str(event)[:48],
                   "prev": prev, **safe}
            blob = json.dumps(rec, sort_keys=True, ensure_ascii=False)
            rec["hash"] = hashlib.sha256(blob.encode("utf-8")).hexdigest()
            path = _audit_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            _AUDIT["prev"] = rec["hash"]
    except Exception:                                   # noqa: BLE001
        pass


def audit_tail(limit: int = 10) -> List[Dict[str, Any]]:
    try:
        lines = _audit_path().read_text(encoding="utf-8").splitlines()
        return [json.loads(l) for l in lines[-max(1, int(limit)):] if l.strip()]
    except Exception:                                   # noqa: BLE001
        return []


def audit_verify() -> Dict[str, Any]:
    try:
        lines = [l for l in _audit_path().read_text(encoding="utf-8").splitlines()
                 if l.strip()]
    except Exception:                                   # noqa: BLE001
        return {"ok": True, "entries": 0, "note": "no audit yet"}
    prev = "0" * 64
    for i, line in enumerate(lines):
        rec = json.loads(line)
        stored = rec.pop("hash", "")
        if hashlib.sha256(json.dumps(rec, sort_keys=True, ensure_ascii=False)
                          .encode("utf-8")).hexdigest() != stored:
            return {"ok": False, "entries": len(lines), "broken_at": i}
        if rec.get("prev") != prev:
            return {"ok": False, "entries": len(lines), "broken_at": i,
                    "reason": "chain"}
        prev = stored
    return {"ok": True, "entries": len(lines)}


# ---------------------------------------------------------------------------
# Default graph + tool + router
# ---------------------------------------------------------------------------

_DEFAULT: Dict[str, GraphRAG] = {}


def get_graph() -> GraphRAG:
    """Lazy default graph (persisted JSON se load, warna empty)."""
    if "g" not in _DEFAULT:
        try:
            _DEFAULT["g"] = GraphRAG.load()
        except Exception:                               # noqa: BLE001
            _DEFAULT["g"] = GraphRAG()
    return _DEFAULT["g"]


def reset_graph() -> GraphRAG:
    _DEFAULT["g"] = GraphRAG()
    return _DEFAULT["g"]


def _fmt_entities(rows: Sequence[Dict[str, Any]]) -> str:
    return "\n".join(f"   • {r['name']} ({r['type']}) {r.get('score', r.get('weight', ''))}"
                     for r in rows) or "   (none)"


def tool_graphrag(op: str = "check", text: str = "", query: str = "",
                  top_k: int = 5, mode: str = "hybrid", path: str = "",
                  limit: int = 20) -> str:
    """GraphRAG tool. Returns text; never raises."""
    try:
        action = str(op or "check").strip().lower()
        graph = get_graph()
        if action in ("check", "status"):
            view = stats_view()
            return (f"🕸️ GRAPHRAG LAYER {VERSION} [{LICENSE}]\n"
                    f"   docs={graph.docs} chunks={len(graph.chunks)} "
                    f"entities={len(graph.entities)} relations={len(graph.relations)} "
                    f"communities={len(graph.communities)}\n"
                    f"   runs={view['runs']} queries={view['queries']} "
                    f"graph={_graph_path()}")
        if action == "ingest":
            if not text.strip():
                return "❌ ingest needs `text` (multi-line ok)"
            docs = [d.strip() for d in text.split("\n---\n") if d.strip()] or [text]
            out = graph.ingest(docs)
            graph.detect_communities()
            graph.save(path or None)
            _persist_stats()
            return ("✅ " + json.dumps(out, ensure_ascii=False)
                    + f" communities={len(graph.communities)}")
        if action == "entities":
            rows = sorted(graph.entities.values(),
                          key=lambda e: (-e["mentions"], e["name"]))[:max(1, int(limit))]
            return ("🕸️ " + f"{len(graph.entities)} entities · top {len(rows)}:\n"
                    + "\n".join(f"   • {e['name']} [{e['type']}] mentions={e['mentions']} "
                                f"degree={e['degree']} chunks={len(e['chunks'])}"
                                for e in rows))
        if action == "relations":
            rows = sorted(graph.relations.values(),
                          key=lambda r: -r["weight"])[:max(1, int(limit))]
            name = {eid: e["name"] for eid, e in graph.entities.items()}
            return ("🔗 " + f"{len(graph.relations)} relations · top {len(rows)}:\n"
                    + "\n".join(f"   • {name.get(r['src'], r['src'])} -[{r['label']}]-> "
                                f"{name.get(r['dst'], r['dst'])} w={r['weight']}"
                                for r in rows))
        if action == "neighbors":
            rows = graph.neighbors(query or text, limit=max(1, int(limit)))
            return "🔎 neighbors:\n" + _fmt_entities(rows)
        if action == "communities":
            rows = sorted(graph.communities.values(),
                          key=lambda c: (c["level"], -c["size"]))[:max(1, int(limit))]
            return ("🧩 " + f"{len(graph.communities)} communities:\n"
                    + "\n".join(f"   • {c['id']} L{c['level']} size={c['size']} "
                                f"rank={c['rank']} — {c['title'][:70]}" for c in rows))
        if action == "report":
            matches = [c for cid, c in graph.communities.items()
                       if cid == (query or text) or c["id"] == (query or text)]
            if not matches:
                return "❌ report needs a community id (see op=communities)"
            c = matches[0]
            return (f"📄 {c['id']} L{c['level']} size={c['size']} rank={c['rank']}\n"
                    f"   title: {c['title']}\n   rating: {c['rating']}\n"
                    f"   members: {', '.join(graph.entities[e]['name'] for e in c['members'][:8])}\n"
                    f"   summary: {c['summary'][:600]}")
        if action in ("local", "global", "hybrid", "search"):
            q = query or text
            if not q:
                return "❌ search needs `query`"
            which = {"local": "local", "global": "global",
                     "hybrid": "hybrid", "search": mode}.get(action, "hybrid")
            which = which if which in ("local", "global", "hybrid") else "hybrid"
            fn = {"local": graph.local_search, "global": graph.global_search,
                  "hybrid": graph.hybrid_search}[which]
            result = fn(q, k=max(1, int(top_k)))
            head = f"🔍 {result['mode']} search: {q[:70]}"
            body = result["answer"][:900] or "(no answer)"
            cits = ", ".join(result["citations"][:8])
            lines = [head, f"   {body}", f"   citations: {cits}"]
            if result.get("entities"):
                lines.append("   entities: " + ", ".join(e["name"] for e in result["entities"]))
            return "\n".join(lines)
        if action == "stats":
            return "📊 " + json.dumps(graph.stats(), ensure_ascii=False)
        if action == "save":
            return "💾 saved: " + graph.save(path or None)
        if action == "load":
            _DEFAULT["g"] = GraphRAG.load(path or None)
            return ("📂 loaded: " + json.dumps(_DEFAULT["g"].stats(), ensure_ascii=False))
        if action == "audit":
            return "📜 " + json.dumps(audit_tail(limit), ensure_ascii=False)[:1500]
        if action == "verify":
            return "🔐 " + json.dumps(audit_verify(), ensure_ascii=False)
        if action == "reset":
            reset_graph()
            return "♻️ " + json.dumps(reset_stats(), ensure_ascii=False)
        if action == "demo":
            out = demo()
            return ("🧪 demo: " + json.dumps(out["checks"], ensure_ascii=False)
                    + "\n   eval=" + json.dumps(out["eval"], ensure_ascii=False))
        if action == "bench":
            return "🏎️ " + json.dumps(bench(max(3, int(top_k))), ensure_ascii=False)
        return ("❌ unknown op: " + str(op) + " — use check|ingest|entities|"
                "relations|neighbors|communities|report|local|global|hybrid|"
                "stats|save|load|audit|verify|demo|bench|reset")
    except Exception as exc:                            # noqa: BLE001
        return f"❌ graphrag error: {exc}"


def handle_graphrag_command(text: str, user_input: str = "") -> Optional[str]:
    raw = str(text or "").strip()
    if not raw:
        return None
    head, _, rest = raw.partition(" ")
    if head.lower() not in ("graphrag", "graph_rag", "ms_graphrag"):
        return None
    if not rest:
        return tool_graphrag("check")
    sub, _, tail = rest.partition(" ")
    sub = sub.lower()
    _audit("command", sub=sub)
    if sub in ("check", "entities", "relations", "communities", "stats",
               "audit", "verify", "reset", "demo", "save", "load"):
        return tool_graphrag(sub)
    if sub == "bench":
        return tool_graphrag("bench", top_k=max(3, int(tail or 10)))
    if sub == "ingest":
        return tool_graphrag("ingest", text=tail)
    if sub in ("local", "global", "hybrid", "search"):
        return tool_graphrag(sub, query=tail)
    if sub == "neighbors":
        return tool_graphrag("neighbors", query=tail)
    if sub == "report":
        return tool_graphrag("report", query=tail)
    return f"❌ unknown subcommand {sub!r}"


def graphrag_get_info() -> Dict[str, Any]:
    return {"name": "graphrag", "version": VERSION, "license": LICENSE,
            "upstream": "microsoft/graphrag",
            "features": ["chunk", "extract", "resolve", "communities", "reports",
                         "local_search", "global_search", "hybrid_search",
                         "evaluate_retrieval", "save/load"],
            "routes": ["graphrag", "graph_rag", "ms_graphrag"]}


# ---------------------------------------------------------------------------
# Demo + bench
# ---------------------------------------------------------------------------

_DEMO_DOCS = [
    "OKTIMAS is an AI agent built by Hassan Ali. OKTIMAS uses Docker for "
    "sandboxed tools. Hassan Ali founded OKTIMAS in Lahore. The agent runs on "
    "Postgres for memory and Redis for caching.",
    "Docker is a container runtime. OKTIMAS uses Docker to isolate risky "
    "commands. Docker depends on the Linux kernel for namespaces. Postgres is a "
    "database used by OKTIMAS memory layer.",
    "Redis is an in-memory cache. OKTIMAS uses Redis for the GPTCache layer. "
    "Redis runs on Linux servers. The memory layer integrates with Postgres and "
    "Redis.",
    "Hassan Ali is a student in Lahore. Hassan Ali works on OKTIMAS daily. "
    "Lahore is a city in Pakistan. The AI agent team uses Python for tooling.",
]


def demo() -> Dict[str, Any]:
    g = GraphRAG()
    g.ingest(_DEMO_DOCS, doc_ids=[f"d{i}" for i in range(len(_DEMO_DOCS))],
             chunk_size=320, overlap=40)
    g.detect_communities(levels=2)
    checks: Dict[str, bool] = {}

    checks["chunks_created"] = len(g.chunks) >= 4
    checks["entities_found"] = len(g.entities) >= 8
    checks["relations_found"] = len(g.relations) >= 5
    checks["oktimas_present"] = any("oktimas" in e["name"].casefold()
                                    for e in g.entities.values())
    checks["community_hierarchy"] = ({c["level"] for c in g.communities.values()}
                                     >= {0, 1})
    checks["reports_have_summary"] = all(c["summary"] for c in g.communities.values())

    local = g.local_search("What does OKTIMAS use for caching?")
    checks["local_entities"] = any("redis" in e["name"].casefold() or
                                   "oktimas" in e["name"].casefold()
                                   for e in local["entities"])
    checks["local_answer"] = "redis" in local["answer"].casefold()

    glob = g.global_search("agent memory database")
    checks["global_reports"] = len(glob["reports"]) >= 1
    checks["global_citations"] = all(r["id"] in glob["citations"]
                                     for r in glob["reports"])

    hyb = g.hybrid_search("Docker sandbox isolation")
    checks["hybrid_has_both"] = bool(hyb["local"]["chunks"]) and bool(hyb["global"]["reports"])

    nbrs = g.neighbors("OKTIMAS")
    checks["neighbors"] = len(nbrs) >= 2
    checks["deterministic"] = (g.local_search("Redis cache")["citations"]
                               == g.local_search("Redis cache")["citations"])

    case = [{"query": "Which cache does OKTIMAS use?",
             "expected_entities": ["Redis"],
             "expected_terms": ["redis"]},
            {"query": "What isolates risky commands?",
             "expected_entities": ["Docker"],
             "expected_terms": ["docker"]}]
    ev = evaluate_retrieval(g, case)
    checks["eval_recall"] = ev["entity_recall"] >= 0.5

    _bump("runs")
    _persist_stats()
    _audit("demo", entities=len(g.entities), communities=len(g.communities))
    return {"docs": len(_DEMO_DOCS), "entities": len(g.entities),
            "relations": len(g.relations), "communities": len(g.communities),
            "checks": checks, "eval": ev}


def bench(n_docs: int = 60) -> Dict[str, Any]:
    n_docs = max(3, int(n_docs))
    docs = []
    for i in range(n_docs):
        base = _DEMO_DOCS[i % len(_DEMO_DOCS)]
        docs.append(f"{base} Instance {i} references service_{i}.")
    g = GraphRAG()
    t0 = time.perf_counter()
    g.ingest(docs, chunk_size=400, overlap=60)
    ingest_ms = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    g.detect_communities(levels=2)
    comm_ms = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    g.local_search("OKTIMAS Docker cache")
    local_ms = (time.perf_counter() - t0) * 1000.0
    t0 = time.perf_counter()
    g.global_search("agent memory database")
    global_ms = (time.perf_counter() - t0) * 1000.0
    return {"docs": n_docs, "chunks": len(g.chunks),
            "entities": len(g.entities), "relations": len(g.relations),
            "communities": len(g.communities),
            "ingest_ms": round(ingest_ms, 1),
            "communities_ms": round(comm_ms, 1),
            "local_ms": round(local_ms, 1),
            "global_ms": round(global_ms, 1)}
