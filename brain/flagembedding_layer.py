"""FlagEmbedding / BGE Layer — brain/flagembedding_layer.py

Feature adopted: FlagOpen/FlagEmbedding (**MIT**, LICENSE verbatim + ORIGIN.md
in `external/flagembedding/`). Gap-check: #38 Sentence-Transformers dense
embeddings deta hai aur #41 ColBERT late interaction, par **BGE family** ka
retrieval recipe missing tha:

  * query-only instruction prefix (`Represent this sentence for searching
    relevant passages:`), upstream BGE v1.5 convention
  * `encode_queries` vs `encode_corpus` asymmetry
  * BGE-M3 ke teen modes — **dense + sparse(lexical) + multi-vector** — aur
    unka weighted hybrid score
  * cross-encoder **reranker** (`compute_score`, sigmoid-normalized)
  * **hard-negative mining** (top-k non-relevant with margin)

Native house port (stdlib-only, offline, deterministic seed):

  * `AbsEmbedder`        — shared encode/similarity/search surface
  * `BGEEmbedder`        — dense encoder (word + bigram signed hashing,
                           instruction prefix, max_length truncation, L2)
  * `BGEM3Embedder`      — dense + sparse term weights + multi-vector
                           (ColBERT-style MaxSim), `hybrid_score(weights)`
  * `FlagReranker`       — cross-encoder proxy: idf-less coverage, bigram
                           overlap, proximity window, length normalisation
  * `mine_hard_negatives`— deterministic hard-negative set builder
  * `evaluate_retrieval` — recall@k, MRR, nDCG@k
  * `MODEL_CARDS`        — bge-small/base/large-en-v1.5, bge-m3, rerankers
  * hash-chained redacted audit

Honest parity notes (docs/flagembedding_layer.md):
  * Upstream BGE models BERT/XLM-R checkpoints hain; yahan deterministic hashed
    embeddings hain (no weights, no GPU, no model download). Retrieval recipe
    (instructions, sparse weights, multi-vector, rerank scoring) port hui hai,
    neural quality nahi.
  * `bge-m3` yahan 1024-d card dikhata hai par hashing dim configurable hai;
    multilingual coverage tokenizer-level hai, learned cross-lingual nahi.
  * Reranker asli cross-encoder nahi — lexical/semantic cross features hain
    (documented limitation, no API key, no inference server).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

try:                                        # package import
    from brain.colbert_layer import encode_tokens as _colbert_tokens
    from brain.colbert_layer import maxsim as _maxsim
except Exception:                           # pragma: no cover - direct run
    from colbert_layer import encode_tokens as _colbert_tokens
    from colbert_layer import maxsim as _maxsim

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/FlagOpen/FlagEmbedding"
LICENSE = "MIT"
SEED = 1337

MAX_DIM = 4096
MAX_TOKENS = 512
MAX_K = 200

_TERM_RE = re.compile(r"[^\W_]+", re.UNICODE)

_DATA_DIR = Path(__file__).resolve().parent / "data"
_AUDIT_DEFAULT = _DATA_DIR / "flagembedding_audit.jsonl"

QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "

MODEL_CARDS: Dict[str, Dict[str, Any]] = {
    "bge-small-en-v1.5": {"dim": 384, "lang": "en", "max_length": 512,
                          "kind": "dense", "instruction": QUERY_INSTRUCTION},
    "bge-base-en-v1.5": {"dim": 768, "lang": "en", "max_length": 512,
                         "kind": "dense", "instruction": QUERY_INSTRUCTION},
    "bge-large-en-v1.5": {"dim": 1024, "lang": "en", "max_length": 512,
                          "kind": "dense", "instruction": QUERY_INSTRUCTION},
    "bge-m3": {"dim": 1024, "lang": "multilingual", "max_length": 8192,
               "kind": "multi", "instruction": "",
               "modes": ["dense", "sparse", "colbert"]},
    "bge-reranker-base": {"dim": 0, "lang": "en", "max_length": 512,
                          "kind": "reranker", "instruction": ""},
    "bge-reranker-v2-m3": {"dim": 0, "lang": "multilingual", "max_length": 8192,
                           "kind": "reranker", "instruction": ""},
}

DEFAULT_WEIGHTS = (0.4, 0.2, 0.4)          # dense, sparse, colbert (upstream)

_USAGE = (
    "bge: check | models | encode <text> | search <query> <corpus||corpus> [k] | "
    "score <query> <passage> | rerank <query> <doc||doc> [k] | "
    "m3 <query> <passage> | mine <query> <corpus||corpus> [k] | demo | bench | "
    "audit [n] | verify"
)


# ------------------------------------------------------------------ plumbing
def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_FLAGEMBEDDING_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _sha(text: str) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


_AUDIT_LOCK = threading.Lock()


def audit(event: str, **fields: Any) -> Dict[str, Any]:
    """Append-only hash chain; texts/vectors kabhi log nahi hotay."""
    with _AUDIT_LOCK:
        path = audit_path()
        prev = ""
        try:
            if path.exists():
                lines = path.read_text(encoding="utf-8").splitlines()
                if lines:
                    try:
                        prev = str(json.loads(lines[-1]).get("hash", ""))
                    except Exception:
                        prev = ""
        except OSError:
            prev = ""
        rec = {"ts": _now(), "event": str(event)[:64],
               "fields": fields, "prev": prev}
        rec["hash"] = _sha(json.dumps(rec, sort_keys=True, ensure_ascii=False))
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def verify_audit() -> Dict[str, Any]:
    path = audit_path()
    if not path.exists():
        return {"ok": True, "entries": 0, "broken": []}
    broken: List[int] = []
    prev = ""
    entries = 0
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        line = line.strip()
        if not line:
            continue
        entries += 1
        try:
            rec = json.loads(line)
        except Exception:
            broken.append(i)
            continue
        claimed = str(rec.pop("hash", ""))
        if str(rec.get("prev", "")) != prev:
            broken.append(i)
        if _sha(json.dumps(rec, sort_keys=True, ensure_ascii=False)) != claimed:
            broken.append(i)
        prev = claimed
    return {"ok": not broken, "entries": entries, "broken": sorted(set(broken))}


# --------------------------------------------------------------------- math
def tokenize(text: Any) -> List[str]:
    return _TERM_RE.findall(str(text or "").lower())


def normalize(vec: Sequence[float]) -> List[float]:
    norm = math.sqrt(sum(v * v for v in vec))
    if norm <= 0.0:
        return [0.0 for _ in vec]
    return [v / norm for v in vec]


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1.0 / (1.0 + z)
    z = math.exp(x)
    return z / (1.0 + z)


@lru_cache(maxsize=16384)
def _hash_vector(token: str, dim: int) -> Tuple[float, ...]:
    """Signed hashing per dimension; blake2b 64-byte cap ke liye chunked."""
    raw = [0.0] * dim
    for start in range(0, dim, 64):
        digest = hashlib.blake2b(f"{token}|{start}".encode("utf-8"),
                                 digest_size=64).digest()
        for offset, byte in enumerate(digest):
            idx = start + offset
            if idx >= dim:
                break
            sign = 1.0 if byte & 1 else -1.0
            raw[idx] = sign * (((byte >> 1) & 0x7F) / 127.0)
    return tuple(raw)


def hash_embed(text: Any, dim: int, max_length: int = MAX_TOKENS,
               normalize_out: bool = True) -> List[float]:
    """Word + bigram signed hashing, sublinear tf, optional L2 normalize."""
    terms = tokenize(text)[:max_length]
    if not terms:
        return [0.0] * dim
    counts: Dict[str, int] = {}
    for term in terms:
        counts[term] = counts.get(term, 0) + 1
    vec = [0.0] * dim
    for term, tf in counts.items():
        weight = 1.0 + math.log(tf)
        hv = _hash_vector(term, dim)
        for i in range(dim):
            vec[i] += weight * hv[i]
    for left, right in zip(terms, terms[1:]):
        hv = _hash_vector(f"{left}_{right}", dim)
        for i in range(dim):
            vec[i] += 0.5 * hv[i]
    return normalize(vec) if normalize_out else vec


def sparse_weights(text: Any, max_length: int = MAX_TOKENS
                   ) -> Dict[str, float]:
    """BGE-M3 lexical weights: sublinear tf, normalized to max 1.0."""
    terms = tokenize(text)[:max_length]
    if not terms:
        return {}
    counts: Dict[str, int] = {}
    for term in terms:
        counts[term] = counts.get(term, 0) + 1
    raw = {term: 1.0 + math.log(tf) for term, tf in counts.items()}
    top = max(raw.values()) or 1.0
    return {term: round(weight / top, 6) for term, weight in sorted(raw.items())}


def sparse_dot(left: Dict[str, float], right: Dict[str, float]) -> float:
    if not left or not right:
        return 0.0
    if len(left) > len(right):
        left, right = right, left
    return sum(weight * right.get(term, 0.0) for term, weight in left.items())


def sparse_similarity(left: Dict[str, float], right: Dict[str, float]) -> float:
    """Cosine-like normalization of lexical weight vectors."""
    if not left or not right:
        return 0.0
    a = math.sqrt(sum(v * v for v in left.values()))
    b = math.sqrt(sum(v * v for v in right.values()))
    if a <= 0 or b <= 0:
        return 0.0
    return sparse_dot(left, right) / (a * b)


# ---------------------------------------------------------------- embedders
class AbsEmbedder:
    """Shared surface for BGE embedders (`encode`, `similarity`, `search`)."""

    def __init__(self, model: str = "bge-small-en-v1.5", dim: int = 0,
                 normalize_embeddings: bool = True,
                 max_length: int = 0,
                 query_instruction: Optional[str] = None):
        self.model = str(model)
        card = MODEL_CARDS.get(self.model, {})
        self.card = dict(card)
        self.dim = int(dim or card.get("dim") or 256)
        if self.dim < 8 or self.dim > MAX_DIM:
            raise ValueError(f"dim out of range (8..{MAX_DIM})")
        self.normalize_embeddings = bool(normalize_embeddings)
        self.max_length = int(max_length or card.get("max_length") or 512)
        self.max_length = max(1, min(self.max_length, MAX_TOKENS))
        base = card.get("instruction", "")
        self.query_instruction = (base if query_instruction is None
                                  else str(query_instruction))
        self.encoded = 0

    # ---- encoding
    def _embed(self, text: Any, is_query: bool = False) -> List[float]:
        body = str(text or "")
        if is_query and self.query_instruction:
            body = self.query_instruction + body
        vec = hash_embed(body, self.dim, self.max_length,
                         self.normalize_embeddings)
        self.encoded += 1
        return vec

    def encode(self, texts: Any, is_query: bool = False) -> List[List[float]]:
        items = [texts] if isinstance(texts, str) else list(texts or [])
        return [self._embed(t, is_query) for t in items]

    def encode_queries(self, texts: Any) -> List[List[float]]:
        return self.encode(texts, True)

    def encode_corpus(self, texts: Any) -> List[List[float]]:
        return self.encode(texts, False)

    # ---- similarity
    def similarity(self, left: Any, right: Any) -> float:
        return round(dot(self._embed(left), self._embed(right)), 6)

    def similarity_matrix(self, queries: Sequence[Any],
                          docs: Sequence[Any]) -> List[List[float]]:
        qvecs = [self._embed(q) for q in queries]
        dvecs = [self._embed(d) for d in docs]
        return [[round(dot(q, d), 6) for d in dvecs] for q in qvecs]

    def semantic_search(self, query: Any, corpus: Sequence[Any], k: int = 5,
                        ids: Optional[Sequence[str]] = None
                        ) -> List[Dict[str, Any]]:
        items = list(corpus)
        names = ([str(i) for i in ids] if ids is not None else
                 [str(doc.get("id", pos)) if isinstance(doc, dict) else str(pos)
                  for pos, doc in enumerate(items)])
        if len(names) != len(items):
            raise ValueError("ids and corpus length mismatch")
        qv = self._embed(query, True)
        rows = []
        for name, doc in zip(names, items):
            text = doc.get("text", "") if isinstance(doc, dict) else str(doc)
            rows.append({"id": name,
                         "score": round(dot(qv, self._embed(text)), 6)})
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        audit("semantic_search", model=self.model, k=int(k), corpus=len(items))
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def stats(self) -> Dict[str, Any]:
        return {"model": self.model, "dim": self.dim,
                "max_length": self.max_length,
                "normalize": self.normalize_embeddings,
                "instruction": bool(self.query_instruction),
                "encoded": self.encoded, "kind": "dense"}


class BGEEmbedder(AbsEmbedder):
    """Dense BGE embedder (upstream `FlagModel` dense path)."""

    def embed_query(self, text: Any) -> List[float]:
        return self._embed(text, True)

    def embed_document(self, text: Any) -> List[float]:
        return self._embed(text, False)


class BGEM3Embedder(AbsEmbedder):
    """BGE-M3: dense + sparse + multi-vector (ColBERT-style) in one call."""

    def __init__(self, model: str = "bge-m3", dim: int = 0,
                 colbert_dim: int = 32,
                 normalize_embeddings: bool = True, max_length: int = 0,
                 query_instruction: Optional[str] = None):
        super().__init__(model, dim, normalize_embeddings, max_length,
                         query_instruction if query_instruction is not None
                         else "")
        self.colbert_dim = max(8, min(int(colbert_dim), 128))
        self.kind = "multi"

    def encode_multi(self, text: Any, is_query: bool = False
                     ) -> Dict[str, Any]:
        body = str(text or "")
        dense = self._embed(body, is_query)
        sparse = sparse_weights(body, self.max_length)
        multi = _colbert_tokens(tokenize(body)[:self.max_length],
                                self.colbert_dim)
        return {"dense": dense, "sparse": sparse, "colbert": multi}

    def hybrid_score(self, left: Any, right: Any,
                     weights: Sequence[float] = DEFAULT_WEIGHTS,
                     is_query_left: bool = True) -> Dict[str, Any]:
        w = list(weights)
        if len(w) != 3:
            raise ValueError("weights must be [dense, sparse, colbert]")
        a = self.encode_multi(left, is_query_left)
        b = self.encode_multi(right, False)
        dense = dot(a["dense"], b["dense"])
        sparse = sparse_similarity(a["sparse"], b["sparse"])
        multi = _maxsim(a["colbert"], b["colbert"])
        multi_norm = multi / max(1, len(a["colbert"]))
        total = (w[0] * dense + w[1] * sparse + w[2] * multi_norm)
        return {"dense": round(dense, 6), "sparse": round(sparse, 6),
                "colbert": round(multi_norm, 6), "score": round(total, 6),
                "weights": w}

    def search_multi(self, query: Any, corpus: Sequence[Any], k: int = 5,
                     weights: Sequence[float] = DEFAULT_WEIGHTS
                     ) -> List[Dict[str, Any]]:
        rows = []
        for i, doc in enumerate(corpus):
            text = doc.get("text", "") if isinstance(doc, dict) else str(doc)
            name = doc.get("id", str(i)) if isinstance(doc, dict) else str(i)
            out = self.hybrid_score(query, text, weights)
            rows.append({"id": str(name), "score": out["score"],
                         "modes": {kk: out[kk] for kk in
                                   ("dense", "sparse", "colbert")}})
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def stats(self) -> Dict[str, Any]:
        stats = super().stats()
        stats.update({"kind": "multi", "colbert_dim": self.colbert_dim,
                      "modes": ["dense", "sparse", "colbert"],
                      "default_weights": list(DEFAULT_WEIGHTS)})
        return stats


# ---------------------------------------------------------------- reranker
class FlagReranker:
    """Cross-encoder proxy: coverage + bigram + proximity + length features."""

    def __init__(self, model: str = "bge-reranker-base", max_length: int = 512,
                 normalize: bool = True):
        self.model = str(model)
        self.max_length = max(1, min(int(max_length), MAX_TOKENS))
        self.normalize_scores = bool(normalize)
        self.scored = 0

    # ---- features
    def features(self, query: Any, passage: Any) -> Dict[str, float]:
        qterms = tokenize(query)[:self.max_length]
        pterms = tokenize(passage)[:self.max_length]
        if not qterms or not pterms:
            return {"coverage": 0.0, "bigram": 0.0, "proximity": 0.0,
                    "length": 0.0, "raw": 0.0}
        qset, pset = set(qterms), set(pterms)
        overlap = qset & pset
        coverage = len(overlap) / len(qset)
        qbigrams = {f"{a}_{b}" for a, b in zip(qterms, qterms[1:])}
        pbigrams = {f"{a}_{b}" for a, b in zip(pterms, pterms[1:])}
        bigram = (len(qbigrams & pbigrams) / len(qbigrams)) if qbigrams else 0.0
        positions: Dict[str, List[int]] = {}
        for pos, term in enumerate(pterms):
            if term in qset:
                positions.setdefault(term, []).append(pos)
        if len(positions) >= 2:
            span = (max(min(v) for v in positions.values())
                    - min(min(v) for v in positions.values()))
            proximity = 1.0 / (1.0 + abs(span))
        elif positions:
            proximity = 0.5
        else:
            proximity = 0.0
        length = math.log(1.0 + len(pterms)) / math.log(1.0 + self.max_length)
        raw = (2.0 * coverage + 1.2 * bigram + 0.6 * proximity
               - 0.35 * length)
        return {"coverage": round(coverage, 6), "bigram": round(bigram, 6),
                "proximity": round(proximity, 6),
                "length": round(length, 6), "raw": round(raw, 6)}

    def score(self, query: Any, passage: Any) -> float:
        self.scored += 1
        raw = self.features(query, passage)["raw"]
        return round(sigmoid(4.0 * (raw - 0.6)), 6) if self.normalize_scores \
            else round(raw, 6)

    def compute_score(self, pairs: Sequence[Sequence[Any]],
                      normalize: Optional[bool] = None) -> List[float]:
        if normalize is not None:
            self.normalize_scores = bool(normalize)
        out = [self.score(p[0], p[1]) for p in pairs]
        audit("rerank", model=self.model, pairs=len(out))
        return out

    def rerank(self, query: Any, docs: Sequence[Any], k: int = 5
               ) -> List[Dict[str, Any]]:
        rows = []
        for pos, doc in enumerate(docs):
            text = doc.get("text", "") if isinstance(doc, dict) else str(doc)
            name = doc.get("id", str(pos)) if isinstance(doc, dict) else str(pos)
            feats = self.features(query, text)
            rows.append({"id": str(name), "text": text,
                         "score": round(sigmoid(4.0 * (feats["raw"] - 0.6)), 6),
                         "features": feats})
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def stats(self) -> Dict[str, Any]:
        return {"model": self.model, "max_length": self.max_length,
                "normalize": self.normalize_scores, "scored": self.scored,
                "kind": "reranker"}


# ------------------------------------------------------- hard negatives
def mine_hard_negatives(embedder: Any, queries: Sequence[Any],
                        corpus: Sequence[Any],
                        positives: Optional[Dict[str, Sequence[str]]] = None,
                        top_n: int = 5, search_k: int = 20,
                        margin: float = 0.0) -> List[Dict[str, Any]]:
    """Top-scoring non-positive docs per query (upstream `HardNegatives`).

    `margin` drops negatives whose score is too close to the best positive
    (they are likely false negatives).
    """
    items = list(corpus)
    ids = [str(d.get("id", i)) if isinstance(d, dict) else str(i)
           for i, d in enumerate(items)]
    texts = [d.get("text", "") if isinstance(d, dict) else str(d) for d in items]
    pos_map = {str(k): {str(x) for x in v} for k, v in (positives or {}).items()}
    out: List[Dict[str, Any]] = []
    for query in queries:
        qkey = str(query)
        ranked = embedder.semantic_search(query, texts, search_k, ids)
        pos_ids = pos_map.get(qkey, set())
        best_pos = max((r["score"] for r in ranked if r["id"] in pos_ids),
                       default=0.0)
        negatives = [{"id": r["id"], "score": r["score"]} for r in ranked
                     if r["id"] not in pos_ids
                     and (not pos_ids or r["score"] <= best_pos - margin)]
        out.append({"query": qkey, "positives": sorted(pos_ids),
                    "negatives": negatives[:max(1, int(top_n))],
                    "best_positive_score": round(best_pos, 6)})
    audit("mine_hard_negatives", queries=len(out), corpus=len(items))
    return out


# ---------------------------------------------------------- evaluation
def evaluate_retrieval(embedder: Any, queries: Sequence[Any],
                       corpus: Sequence[Any],
                       qrels: Dict[str, Sequence[str]], k: int = 5
                       ) -> Dict[str, Any]:
    items = list(corpus)
    ids = [str(d.get("id", i)) if isinstance(d, dict) else str(i)
           for i, d in enumerate(items)]
    texts = [d.get("text", "") if isinstance(d, dict) else str(d)
             for d in items]
    n = 0
    recall_sum = mrr_sum = ndcg_sum = 0.0
    for query in queries:
        relevant = {str(x) for x in qrels.get(str(query), [])}
        if not relevant:
            continue
        n += 1
        hits = [r["id"] for r in embedder.semantic_search(query, texts, k, ids)]
        found = [i for i, rid in enumerate(hits) if rid in relevant]
        recall_sum += len(found) / max(1, len(relevant))
        mrr_sum += (1.0 / (found[0] + 1)) if found else 0.0
        dcg = sum(1.0 / math.log2(pos + 2) for pos in found)
        ideal = sum(1.0 / math.log2(pos + 2)
                    for pos in range(min(len(relevant), k)))
        ndcg_sum += dcg / ideal if ideal else 0.0
    if n == 0:
        return {"queries": 0, "k": k, "recall": 0.0, "mrr": 0.0, "ndcg": 0.0}
    return {"queries": n, "k": k, "recall": round(recall_sum / n, 4),
            "mrr": round(mrr_sum / n, 4), "ndcg": round(ndcg_sum / n, 4)}


# ------------------------------------------------------------------- demo
_DEMO_CORPUS = [
    {"id": "d1", "text": "FAISS builds inverted file and HNSW vector indexes"},
    {"id": "d2", "text": "LanceDB stores columnar tables with versions"},
    {"id": "d3", "text": "GraphRAG extracts entities and community reports"},
    {"id": "d4", "text": "LLMLingua compresses long prompts with token budgets"},
    {"id": "d5", "text": "GPTCache caches exact and semantic query responses"},
]


def demo(seed: int = SEED) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    emb = BGEEmbedder("bge-small-en-v1.5", dim=64)
    vec = emb.embed_query("vector indexes")
    check("dense_dim", len(vec) == 64, len(vec))
    check("dense_normalized", abs(sum(v * v for v in vec) - 1.0) < 1e-9,
          round(sum(v * v for v in vec), 6))

    plain = BGEEmbedder("bge-small-en-v1.5", dim=64, query_instruction="")
    with_instr = emb.embed_query("vector indexes")
    without = plain.embed_query("vector indexes")
    check("instruction_changes_query", with_instr != without, True)
    check("instruction_not_applied_to_docs",
          emb.encode_corpus(["vector indexes"])[0] == without, True)

    hits = emb.semantic_search("vector indexes", _DEMO_CORPUS, 1)
    check("semantic_search", hits[0]["id"] == "d1", hits[0]["id"])

    matrix = emb.similarity_matrix(["vector indexes"], _DEMO_CORPUS[:2])
    check("similarity_matrix", len(matrix) == 1 and len(matrix[0]) == 2, matrix)

    reranker = FlagReranker("bge-reranker-base")
    scores = reranker.compute_score([
        ("vector indexes", "FAISS builds vector indexes for search"),
        ("vector indexes", "cooking recipes for dinner"),
    ])
    check("reranker_orders_pairs", scores[0] > scores[1], scores)
    reranked = reranker.rerank("token budgets", _DEMO_CORPUS, 1)
    check("rerank_top1", reranked[0]["id"] == "d4", reranked[0]["id"])

    m3 = BGEM3Embedder("bge-m3", dim=64, colbert_dim=16)
    enc = m3.encode_multi("vector indexes for search")
    check("m3_modes", set(enc) == {"dense", "sparse", "colbert"},
          sorted(enc))
    check("m3_sparse_weights", bool(enc["sparse"])
          and max(enc["sparse"].values()) == 1.0, list(enc["sparse"].items())[:2])
    close = m3.hybrid_score("vector indexes", "FAISS vector indexes")
    far = m3.hybrid_score("vector indexes", "cooking recipes")
    check("m3_hybrid_orders", close["score"] > far["score"],
          [close["score"], far["score"]])
    m3_hits = m3.search_multi("columnar versions", _DEMO_CORPUS, 1)
    check("m3_search", m3_hits[0]["id"] == "d2", m3_hits[0]["id"])

    mined = mine_hard_negatives(emb, ["vector indexes"], _DEMO_CORPUS,
                                positives={"vector indexes": ["d1"]}, top_n=2)
    check("hard_negatives_exclude_positive",
          "d1" not in [n["id"] for n in mined[0]["negatives"]],
          [n["id"] for n in mined[0]["negatives"]])

    ev = evaluate_retrieval(emb, ["vector indexes", "community reports"],
                            _DEMO_CORPUS,
                            {"vector indexes": ["d1"],
                             "community reports": ["d3"]}, k=3)
    check("eval_recall", ev["recall"] >= 0.5, ev["recall"])
    check("eval_ndcg_range", 0.0 <= ev["ndcg"] <= 1.0, ev["ndcg"])
    check("audit_chain", verify_audit()["ok"], verify_audit()["entries"])

    return {"checks": checks,
            "passed": sum(1 for c in checks if c["ok"]),
            "total": len(checks), "ok": all(c["ok"] for c in checks)}


# ------------------------------------------------------------------ bench
def bench(n: int = 200, dim: int = 128, k: int = 5, seed: int = SEED
          ) -> Dict[str, Any]:
    import random
    rng = random.Random(seed)
    vocab = ("agent vector index table version search graph cache prompt "
             "rerank sandbox memory columnar residual centroid late").split()
    corpus = []
    for i in range(n):
        corpus.append({"id": f"b{i:05d}",
                       "text": " ".join(rng.choice(vocab) for _ in range(10))})
    emb = BGEEmbedder("bge-small-en-v1.5", dim=dim)
    t0 = time.perf_counter()
    emb.encode_corpus([d["text"] for d in corpus])
    out: Dict[str, Any] = {"n": n, "dim": dim,
                           "encode_ms": round((time.perf_counter() - t0) * 1000, 2)}
    queries = [" ".join(rng.choice(vocab) for _ in range(3)) for _ in range(5)]

    t0 = time.perf_counter()
    for q in queries:
        emb.semantic_search(q, corpus, k)
    out["search_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    reranker = FlagReranker("bge-reranker-base")
    t0 = time.perf_counter()
    for q in queries:
        reranker.rerank(q, corpus, k)
    out["rerank_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    m3 = BGEM3Embedder("bge-m3", dim=dim, colbert_dim=16)
    t0 = time.perf_counter()
    for q in queries[:2]:
        m3.search_multi(q, corpus[:50], k)
    out["m3_search_ms"] = round((time.perf_counter() - t0) * 1000
                                / max(1, len(queries[:2])), 2)
    return out


# ------------------------------------------------------------------- tool
def models_view() -> str:
    lines = [f"🇧🇬 BGE / FLAGEMBEDDING {VERSION} [{LICENSE}]"]
    for name, card in sorted(MODEL_CARDS.items()):
        lines.append(f"   • {name:<22} dim={card['dim']:<5} "
                     f"kind={card['kind']:<8} lang={card['lang']}")
    lines.append("   " + _USAGE)
    return "\n".join(lines)


def tool_bge(op: str = "check", model: str = "bge-small-en-v1.5",
             text: str = "", query: str = "", corpus: str = "",
             passage: str = "", doc: str = "", k: int = 5,
             dim: int = 0, weights: str = "", limit: int = 20) -> str:
    """Registry tool `bge` — never raises."""
    action = str(op or "check").strip().casefold()
    try:
        if action in ("check", "status", "help"):
            return models_view()
        if action == "models":
            return "✅ " + json.dumps(MODEL_CARDS, ensure_ascii=False,
                                     sort_keys=True)[:8000]
        if action == "encode":
            if "m3" in str(model).lower():
                emb = BGEM3Embedder(model, dim=dim or 0)
                enc = emb.encode_multi(text or query, True)
                return "✅ " + json.dumps(
                    {"dense_dim": len(enc["dense"]),
                     "sparse": len(enc["sparse"]),
                     "colbert_tokens": len(enc["colbert"])}, ensure_ascii=False)
            emb = BGEEmbedder(model, dim=dim or 0)
            vec = emb.embed_query(text or query)
            return "✅ " + json.dumps({"dim": len(vec),
                                       "vector": [round(v, 6) for v in vec[:8]]},
                                      ensure_ascii=False)
        if action == "search":
            items = [d.strip() for d in str(corpus or "").split("||")
                     if d.strip()]
            if not items:
                return "❌ search needs corpus (`a || b`)"
            emb = BGEEmbedder(model, dim=dim or 0)
            rows = emb.semantic_search(query, items, int(k))
            return "✅ " + json.dumps(rows, ensure_ascii=False)[:8000]
        if action == "score":
            emb = BGEEmbedder(model, dim=dim or 0)
            return "✅ " + json.dumps(
                {"similarity": emb.similarity(query, passage or text)},
                ensure_ascii=False)
        if action == "rerank":
            items = [d.strip() for d in str(doc or "").split("||") if d.strip()]
            if not items:
                return "❌ rerank needs docs (`a || b`)"
            reranker = FlagReranker(model if "rerank" in model
                                    else "bge-reranker-base")
            rows = reranker.rerank(query, items, int(k))
            return "✅ " + json.dumps(
                [{"id": r["id"], "score": r["score"]} for r in rows],
                ensure_ascii=False)[:8000]
        if action == "m3":
            m3 = BGEM3Embedder("bge-m3", dim=dim or 0)
            w = [float(x) for x in str(weights).split(",") if x.strip()] \
                or list(DEFAULT_WEIGHTS)
            return "✅ " + json.dumps(m3.hybrid_score(query, passage or text, w),
                                     ensure_ascii=False)
        if action == "mine":
            items = [d.strip() for d in str(corpus or "").split("||")
                     if d.strip()]
            emb = BGEEmbedder(model, dim=dim or 0)
            out = mine_hard_negatives(emb, [query], items, top_n=int(k))
            return "✅ " + json.dumps(out, ensure_ascii=False)[:8000]
        if action == "demo":
            return "✅ " + json.dumps(demo(), ensure_ascii=False)[:8000]
        if action == "bench":
            return "✅ " + json.dumps(bench(), ensure_ascii=False)[:8000]
        if action == "audit":
            path = audit_path()
            if not path.exists():
                return "🇧🇬 bge audit: khaali"
            lines = path.read_text(encoding="utf-8").splitlines()
            return "\n".join(lines[-max(1, min(int(limit), 200)):])
        if action == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:                    # noqa: BLE001
        return "❌ bge %s: %s: %s" % (action, type(exc).__name__,
                                      str(exc)[:160])


def bge_get_info() -> Dict[str, Any]:
    return {"name": "bge", "version": VERSION, "license": LICENSE,
            "upstream": "FlagOpen/FlagEmbedding",
            "features": ["dense_embedder", "query_instruction", "bge_m3",
                         "sparse_weights", "multi_vector", "hybrid_weights",
                         "reranker", "hard_negatives", "evaluate"],
            "routes": ["bge", "flagembedding", "bge_m3"]}


def handle_bge_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    if not t:
        return None
    head, _, rest = t.partition(" ")
    if head.casefold() not in ("bge", "flagembedding", "bge_m3"):
        return None
    if not rest.strip():
        return tool_bge("check")
    sub, _, tail = rest.partition(" ")
    sub = sub.casefold()
    audit("command", sub=sub)
    if sub in ("check", "status", "help", "models", "demo", "bench", "verify"):
        return tool_bge(sub)
    if sub == "encode":
        return tool_bge("encode", text=tail)
    if sub == "search":
        query, _, body = tail.partition("|")
        corpus, _, kk = body.rpartition(" ")
        if kk.isdigit():
            return tool_bge("search", query=query.strip(),
                            corpus=corpus.strip(), k=int(kk))
        return tool_bge("search", query=query.strip(), corpus=body.strip())
    if sub == "score":
        query, _, passage = tail.partition("|")
        return tool_bge("score", query=query.strip(), passage=passage.strip())
    if sub == "rerank":
        query, _, body = tail.partition("|")
        return tool_bge("rerank", query=query.strip(), doc=body.strip())
    if sub == "m3":
        query, _, passage = tail.partition("|")
        return tool_bge("m3", query=query.strip(), passage=passage.strip())
    if sub == "mine":
        query, _, body = tail.partition("|")
        return tool_bge("mine", query=query.strip(), corpus=body.strip())
    if sub == "audit":
        return tool_bge("audit", limit=int(tail) if tail.isdigit() else 20)
    return "❌ " + _USAGE


if __name__ == "__main__":                       # pragma: no cover
    print(models_view())
