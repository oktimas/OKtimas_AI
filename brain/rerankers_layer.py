"""Rerankers Layer — brain/rerankers_layer.py

Feature adopted: AnswerDotAI/rerankers (**Apache-2.0**, LICENSE verbatim +
ORIGIN.md in `external/rerankers/` — tracker row #40 pehle "MIT" kehta tha,
upstream LICENSE check karne par Apache-2.0 (Copyright 2023 Thiago Laitz)
nikla). Gap-check: OKTIMAS mein `retrieval/pipeline.py` ke
paas BM25 + vector hybrid merge hai, par **koi reranking stage nahi**: na
cross-encoder, na late-interaction (MaxSim), na rank fusion (RRF), na cascade,
aur na hi nDCG/MRR/MAP evaluation. `brain/ranx_integration.py` sirf reference
mode adapter hai (pip `ranx` installed nahi). Tracker row #40 `NONE`.

Native house port (stdlib-only, offline, deterministic):

  * BM25Ranker          — Okapi BM25 (k1, b), true df/idf/avgdl
  * TfIdfRanker         — sublinear tf, smoothed idf, cosine
  * OverlapRanker       — idf-weighted query coverage + exact-phrase bonus
  * CrossFeatureRanker  — joint query-document features: coverage, bigram
                          match, term proximity (min span), density
  * ColBERTRanker       — late interaction MaxSim over hashed token vectors
  * RRFRanker           — reciprocal rank fusion of many ranked lists
  * CascadeRanker       — cheap stage -> aggressive stage re-ranking
  * ListwiseRanker      — RankGPT-style sliding window + Borda aggregation,
                          injectable `llm_fn` (khud koi network call nahi)
  * RerankPipeline      — chained stages, score normalization, min_score,
                          top_k, per-stage trace (explainable)
  * ranking metrics     — nDCG@k, MRR@k, MAP@k, precision@k, recall@k, hit@k
  * RerankStore         — named collections (docs + qrels), atomic JSON
  * hash-chained redacted audit (doc text kabhi log nahi hota)

Honest parity note: upstream `rerankers` neural cross-encoders (T5/FlashRank/
Jina/Cohere/mixedbread) ko *model weights* chahiye. Yahan wahi **interface**
(rank(query, docs) -> ranked ids) hai, lekin scoring deterministic lexical/
feature-based hai — koi download, koi API key, koi network nahi. Neural
cross-encoder chahiye to `ListwiseRanker(llm_fn=...)` ya apna ranker object
`RerankPipeline` mein daal do.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
import unicodedata
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/AnswerDotAI/rerankers"
LICENSE = "Apache-2.0"
SEED = 1337

RANKER_NAMES = ("bm25", "tfidf", "overlap", "cross", "colbert", "rrf",
                "cascade", "listwise")
NORMALIZATIONS = ("none", "minmax", "zscore", "softmax")
METRIC_NAMES = ("ndcg", "mrr", "map", "precision", "recall", "hit")

MAX_DOCS = 20_000
MAX_DOC_CHARS = 100_000
MAX_QUERY_CHARS = 4_000
MAX_TOP_K = 1_000
MAX_TOKENS = 512

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "rerank_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "rerank_audit.jsonl"

LOCK = threading.RLock()

_USAGE = (
    "rerank: check | stats | rankers | metrics | collections | create <name> | "
    "add <name> <text|json> | list <name> [n] | drop <name> | "
    "run <name> <query...> [ranker] | score <query> <doc...> | "
    "fuse <json> | eval <json> | demo | bench [n] | audit [n] | verify"
)


# ------------------------------------------------------------------ plumbing
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_RERANK_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_RERANK_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _sha(text: Any) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


_SECRET_RES = (
    re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\bghp_[A-Za-z0-9]{16,}"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{8,}"),
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-]{12,}"),
    re.compile(r"(?i)\b(api[_-]?key|token|secret|password|passwd)"
               r"\b\s*[:=]\s*(\S{6,})"),
)


def mask_secrets(text: Any) -> str:
    s = "" if text is None else str(text)
    for rx in _SECRET_RES:
        if "bearer" in rx.pattern.lower():
            s = rx.sub(lambda m: f"{m.group(1)} ****", s)
        elif "(api" in rx.pattern.lower():
            s = rx.sub(lambda m: f"{m.group(1)}={'*' * 6}"
                                 f"{(m.group(2) or '')[:4]}", s)
        else:
            s = rx.sub(lambda m: m.group(0)[:4] + "*" * 6, s)
    return s


_AUDIT_CACHE: Dict[str, Dict[str, Any]] = {}


def _last_hash(path: Path) -> str:
    try:
        st = path.stat()
    except OSError:
        return ""
    cached = _AUDIT_CACHE.get(str(path))
    if cached and cached.get("size") == st.st_size:
        return str(cached.get("hash", ""))
    last = ""
    try:
        with path.open("rb") as fh:
            fh.seek(max(0, st.st_size - 4096))
            tail = fh.read().decode("utf-8", "ignore").splitlines()
    except OSError:
        tail = []
    for line in reversed(tail):
        line = line.strip()
        if not line:
            continue
        try:
            last = str(json.loads(line).get("hash", ""))
        except Exception:
            last = ""
        break
    _AUDIT_CACHE[str(path)] = {"size": st.st_size, "hash": last}
    return last


def audit(event: str, **fields: Any) -> Dict[str, Any]:
    """Append-only hash-chained audit. Document text NEVER logged."""
    path = audit_path()
    prev = _last_hash(path)
    safe = {k: mask_secrets(v) if isinstance(v, str) else v
            for k, v in fields.items()}
    rec = {"ts": _now(), "event": str(event)[:64], "fields": safe, "prev": prev}
    rec["hash"] = _sha(json.dumps(rec, sort_keys=True, ensure_ascii=False))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        _AUDIT_CACHE[str(path)] = {"size": path.stat().st_size,
                                   "hash": rec["hash"]}
    except OSError:
        pass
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
            if i not in broken:
                broken.append(i)
        prev = claimed
    return {"ok": not broken, "entries": entries, "broken": broken}


def audit_tail(limit: int = 20) -> List[str]:
    path = audit_path()
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return lines[-max(1, min(int(limit or 20), 200)):]


# ------------------------------------------------------------------ text prep
_TOKEN_RE = re.compile(r"[a-z0-9\u0600-\u06ff]+")

STOPWORDS = frozenset(
    "a an the is are was were be been being am do does did doing have has had "
    "having i me my mine you your yours we us our ours they them their theirs "
    "he she his her hers it its this that these those of to in on at for with "
    "about from by as into onto over under and or but if then than so such "
    "can could should would may might must will shall just also very how what "
    "when where who which why whom whose".split()
)


def normalize_text(text: Any) -> str:
    s = unicodedata.normalize("NFKC", "" if text is None else str(text))
    return re.sub(r"\s+", " ", s.casefold()).strip()


def tokenize(text: Any, stopwords: bool = True) -> List[str]:
    toks = _TOKEN_RE.findall(normalize_text(text))
    if stopwords:
        toks = [t for t in toks if t not in STOPWORDS and len(t) > 1]
    else:
        toks = [t for t in toks if t]
    return toks[:MAX_TOKENS]


def as_document(item: Any, index: int = 0) -> Dict[str, Any]:
    if isinstance(item, dict):
        doc_id = str(item.get("id") or item.get("doc_id")
                     or item.get("chunk_id") or f"d{index}")
        text = item.get("text", item.get("content", item.get("document", "")))
        meta = item.get("meta") or {}
    else:
        doc_id = f"d{index}"
        text = item
        meta = {}
    return {"id": doc_id[:120], "text": str(text or "")[:MAX_DOC_CHARS],
            "meta": dict(meta)}


def as_documents(docs: Any) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    seen = set()
    items = docs if isinstance(docs, list) else list(docs or [])
    for i, item in enumerate(items):
        if i >= MAX_DOCS:
            break
        doc = as_document(item, i)
        if not doc["id"] or doc["id"] in seen or not doc["text"].strip():
            continue
        seen.add(doc["id"])
        out.append(doc)
    return out


def _check_query(query: Any) -> str:
    text = str(query or "").strip()
    if not text:
        raise ValueError("empty query")
    if len(text) > MAX_QUERY_CHARS:
        raise ValueError(f"query too long (max {MAX_QUERY_CHARS})")
    return text


def _top_k(k: Any, default: int = 10) -> int:
    try:
        n = int(k)
    except (TypeError, ValueError):
        n = default
    return max(1, min(n, MAX_TOP_K))


def _ranked(scores: Dict[str, float], top_k: int) -> List[Dict[str, Any]]:
    rows = sorted(scores.items(), key=lambda kv: (-kv[1], str(kv[0])))
    return [{"id": i, "score": round(float(s), 6)} for i, s in rows[:top_k]]


def _doc_tokens(docs: Sequence[Dict[str, Any]], stopwords: bool
                ) -> List[List[str]]:
    return [tokenize(d["text"], stopwords) for d in docs]


def _idf_map(corpus: Sequence[Sequence[str]]) -> Dict[str, float]:
    n = len(corpus)
    df: Dict[str, int] = {}
    for toks in corpus:
        for tok in set(toks):
            df[tok] = df.get(tok, 0) + 1
    return {tok: math.log(1.0 + (n - freq + 0.5) / (freq + 0.5))
            for tok, freq in df.items()}


# --------------------------------------------------------------------- rankers
class BaseRanker:
    name = "base"

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        raise NotImplementedError

    def scores(self, query: Any, docs: Any) -> Dict[str, float]:
        return {row["id"]: row["score"] for row in
                self.rank(query, docs, top_k=MAX_TOP_K)}

    def info(self) -> Dict[str, Any]:
        return {"name": self.name, "class": type(self).__name__}


class BM25Ranker(BaseRanker):
    name = "bm25"

    def __init__(self, k1: float = 1.5, b: float = 0.75,
                 stopwords: bool = True):
        self.k1 = max(0.0, float(k1))
        self.b = min(max(float(b), 0.0), 1.0)
        self.stopwords = bool(stopwords)

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        corpus = _doc_tokens(rows, self.stopwords)
        n = len(corpus)
        avgdl = sum(len(t) for t in corpus) / n if n else 0.0
        df: Dict[str, int] = {}
        for toks in corpus:
            for tok in set(toks):
                df[tok] = df.get(tok, 0) + 1
        q_terms = [t for t in tokenize(text, self.stopwords) if t in df]
        scores: Dict[str, float] = {}
        for doc, toks in zip(rows, corpus):
            dl = len(toks)
            tf: Dict[str, int] = {}
            for tok in toks:
                if tok in df:
                    tf[tok] = tf.get(tok, 0) + 1
            score = 0.0
            for term in q_terms:
                freq = tf.get(term, 0)
                if not freq:
                    continue
                idf = math.log(1.0 + (n - df[term] + 0.5) / (df[term] + 0.5))
                denom = freq + self.k1 * (1.0 - self.b
                                          + self.b * dl / (avgdl or 1.0))
                score += idf * (freq * (self.k1 + 1.0)) / (denom or 1.0)
            scores[doc["id"]] = score
        return _ranked(scores, _top_k(top_k, len(rows)))

    def info(self) -> Dict[str, Any]:
        return {**super().info(), "k1": self.k1, "b": self.b}


class TfIdfRanker(BaseRanker):
    name = "tfidf"

    def __init__(self, stopwords: bool = True):
        self.stopwords = bool(stopwords)

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        corpus = _doc_tokens(rows, self.stopwords)
        n = len(corpus)
        df: Dict[str, int] = {}
        for toks in corpus:
            for tok in set(toks):
                df[tok] = df.get(tok, 0) + 1
        idf = {tok: math.log((1.0 + n) / (1.0 + freq)) + 1.0
               for tok, freq in df.items()}
        q_toks = [t for t in tokenize(text, self.stopwords) if t in idf]
        q_weight: Dict[str, float] = {}
        for tok in q_toks:
            q_weight[tok] = q_weight.get(tok, 0.0) + idf[tok]
        q_norm = math.sqrt(sum(w * w for w in q_weight.values())) or 1.0
        scores: Dict[str, float] = {}
        for doc, toks in zip(rows, corpus):
            tf: Dict[str, float] = {}
            for tok in toks:
                if tok in idf:
                    tf[tok] = tf.get(tok, 0.0) + 1.0
            dot = 0.0
            d_norm = 0.0
            for tok, freq in tf.items():
                weight = (1.0 + math.log(freq)) * idf[tok]
                d_norm += weight * weight
                if tok in q_weight:
                    dot += weight * q_weight[tok]
            scores[doc["id"]] = dot / ((math.sqrt(d_norm) or 1.0) * q_norm)
        return _ranked(scores, _top_k(top_k, len(rows)))


class OverlapRanker(BaseRanker):
    """IDF-weighted query coverage + exact phrase bonus (very fast)."""

    name = "overlap"

    def __init__(self, stopwords: bool = True, phrase_bonus: float = 0.15):
        self.stopwords = bool(stopwords)
        self.phrase_bonus = max(0.0, float(phrase_bonus))

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        corpus = _doc_tokens(rows, self.stopwords)
        idf = _idf_map(corpus)
        q_toks = list(dict.fromkeys(tokenize(text, self.stopwords)))
        total = sum(idf.get(tok, 1.0) for tok in q_toks) or 1.0
        needle = normalize_text(text)
        scores: Dict[str, float] = {}
        for doc, toks in zip(rows, corpus):
            present = set(toks)
            got = sum(idf.get(tok, 1.0) for tok in q_toks if tok in present)
            score = got / total
            if needle and needle in normalize_text(doc["text"]):
                score += self.phrase_bonus
            scores[doc["id"]] = score
        return _ranked(scores, _top_k(top_k, len(rows)))


class CrossFeatureRanker(BaseRanker):
    """Joint query-document feature scorer (cross-encoder *shape*, offline)."""

    name = "cross"

    def __init__(self, stopwords: bool = True, w_coverage: float = 0.45,
                 w_bigram: float = 0.25, w_proximity: float = 0.20,
                 w_density: float = 0.10):
        self.stopwords = bool(stopwords)
        self.weights = {"coverage": float(w_coverage),
                        "bigram": float(w_bigram),
                        "proximity": float(w_proximity),
                        "density": float(w_density)}

    def features(self, query: str, doc_text: str) -> Dict[str, float]:
        q = tokenize(query, self.stopwords)
        d = tokenize(doc_text, self.stopwords)
        if not q or not d:
            return {"coverage": 0.0, "bigram": 0.0, "proximity": 0.0,
                    "density": 0.0}
        q_set = list(dict.fromkeys(q))
        d_set = set(d)
        matched = [tok for tok in q_set if tok in d_set]
        coverage = len(matched) / len(q_set)
        q_bi = list(zip(q, q[1:]))
        d_bi = set(zip(d, d[1:]))
        bigram = (sum(1 for pair in q_bi if pair in d_bi) / len(q_bi)
                  if q_bi else 0.0)
        positions = {}
        for pos, tok in enumerate(d):
            if tok in matched and tok not in positions:
                positions[tok] = pos
        if len(positions) == len(q_set) and positions:
            span = max(positions.values()) - min(positions.values()) + 1
            proximity = 1.0 / span
        else:
            proximity = 0.0
        density = len(matched) / math.sqrt(len(d))
        return {"coverage": coverage, "bigram": bigram,
                "proximity": proximity, "density": min(density, 1.0)}

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        scores: Dict[str, float] = {}
        for doc in rows:
            feats = self.features(text, doc["text"])
            scores[doc["id"]] = sum(self.weights[k] * feats[k]
                                    for k in self.weights)
        return _ranked(scores, _top_k(top_k, len(rows)))

    def info(self) -> Dict[str, Any]:
        return {**super().info(), "weights": dict(self.weights)}


_TOKEN_DIM = 64


def token_vector(token: str, dim: int = _TOKEN_DIM) -> List[float]:
    """Deterministic signed hashing vector for one token (L2-normalised).

    sha512 ke 8-byte blocks se pseudo-random values nikalte hain — koi model,
    koi download, koi network nahi. Same token -> same vector hamesha.
    """
    digest = hashlib.sha512(token.encode("utf-8")).digest()
    dim = max(8, int(dim))
    blocks = max(1, dim // 8)
    vec: List[float] = []
    for i in range(blocks):
        start = (i * 8) % 64
        chunk = digest[start:start + 8].ljust(8, b"\x00")
        value = int.from_bytes(chunk, "big") / float(1 << 64)
        vec.append(value * 2.0 - 1.0)
    vec = (vec * ((dim // len(vec)) + 1))[:dim]
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


class ColBERTRanker(BaseRanker):
    """Late interaction: MaxSim over per-token vectors (ColBERT scoring shape)."""

    name = "colbert"

    def __init__(self, stopwords: bool = True, dim: int = _TOKEN_DIM,
                 max_query_tokens: int = 32, max_doc_tokens: int = 128):
        self.stopwords = bool(stopwords)
        self.dim = max(16, min(int(dim), 256))
        self.max_query_tokens = max(1, int(max_query_tokens))
        self.max_doc_tokens = max(1, int(max_doc_tokens))

    def _vec(self, token: str) -> List[float]:
        return token_vector(token, self.dim)

    def maxsim(self, query: str, doc_text: str) -> float:
        q_toks = tokenize(query, self.stopwords)[:self.max_query_tokens]
        d_toks = list(dict.fromkeys(
            tokenize(doc_text, self.stopwords)))[:self.max_doc_tokens]
        if not q_toks or not d_toks:
            return 0.0
        d_vecs = [self._vec(tok) for tok in d_toks]
        total = 0.0
        for tok in q_toks:
            qv = self._vec(tok)
            best = max(sum(a * b for a, b in zip(qv, dv)) for dv in d_vecs)
            total += best
        return total / len(q_toks)

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        scores = {doc["id"]: self.maxsim(text, doc["text"]) for doc in rows}
        return _ranked(scores, _top_k(top_k, len(rows)))


class RRFRanker(BaseRanker):
    """Reciprocal Rank Fusion: score = sum(weight / (k + rank))."""

    name = "rrf"

    def __init__(self, k: int = 60):
        self.k = max(1, int(k))

    def fuse(self, ranked_lists: Sequence[Any],
             weights: Optional[Sequence[float]] = None,
             top_k: int = 10) -> List[Dict[str, Any]]:
        lists = list(ranked_lists or [])
        if weights is None:
            weights = [1.0] * len(lists)
        if len(weights) != len(lists):
            raise ValueError("weights length must match ranked lists")
        total: Dict[str, float] = {}
        for weight, rows in zip(weights, lists):
            for pos, row in enumerate(rows or []):
                doc_id = str(row.get("id") if isinstance(row, dict) else row)
                if not doc_id:
                    continue
                total[doc_id] = total.get(doc_id, 0.0) + (
                    float(weight) / (self.k + pos + 1))
        return _ranked(total, _top_k(top_k, len(total) or 1))

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        rows = as_documents(docs)
        if not rows:
            return []
        bm25 = BM25Ranker().rank(query, rows, top_k=len(rows))
        cross = CrossFeatureRanker().rank(query, rows, top_k=len(rows))
        return self.fuse([bm25, cross], [1.0, 1.0], top_k=top_k)


class CascadeRanker(BaseRanker):
    """Stage 1 cheap over everything, stage 2 reranks survivors only."""

    name = "cascade"

    def __init__(self, stages: Optional[Sequence[Any]] = None,
                 keep: int = 20):
        self.stages = list(stages or [(OverlapRanker(), 50),
                                      (CrossFeatureRanker(), 20)])
        self.keep = max(1, int(keep))

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        current = as_documents(docs)
        if not current:
            return []
        result: List[Dict[str, Any]] = []
        for item in self.stages:
            ranker, keep = item if isinstance(item, (tuple, list)) else (item,
                                                                        self.keep)
            if not current:
                break
            result = ranker.rank(query, current, top_k=_top_k(keep, self.keep))
            by_id = {d["id"]: d for d in current}
            current = [{**by_id[r["id"]], "score": r["score"]}
                       for r in result if r["id"] in by_id]
        return result[: _top_k(top_k, len(result) or 1)]


class ListwiseRanker(BaseRanker):
    """RankGPT-style sliding-window listwise rerank (LLM injectable).

    `llm_fn` diya to prompt banata hai aur permutation parse karta hai.
    Khud koi network call nahi — function aap dete ho. `llm_fn=None` par
    deterministic CrossFeature scoring use hoti hai (offline default).
    """

    name = "listwise"

    def __init__(self, llm_fn: Optional[Callable[[str], str]] = None,
                 window: int = 4, stride: int = 2,
                 fallback: Optional[BaseRanker] = None):
        self.llm_fn = llm_fn
        self.window = max(2, int(window))
        self.stride = max(1, int(stride))
        self.fallback = fallback or CrossFeatureRanker()

    def _prompt(self, query: str, window: Sequence[Dict[str, Any]]) -> str:
        lines = [f"Query: {query}", "",
                 "Rank the passages by relevance. Reply only with ids in",
                 "order, e.g. 3>1>4>2.", ""]
        for doc in window:
            preview = mask_secrets(doc["text"])[:400]
            lines.append(f"[{doc['id']}] {preview}")
        return "\n".join(lines)

    @staticmethod
    def _parse_permutation(reply: Any, ids: Sequence[str]) -> List[str]:
        text = str(reply or "")
        order: List[str] = []
        for token in re.findall(r"[A-Za-z0-9_\-]+", text):
            if token in ids and token not in order:
                order.append(token)
        missing = [i for i in ids if i not in order]
        return order + missing

    def _window_order(self, query: str,
                      window: Sequence[Dict[str, Any]]) -> List[str]:
        ids = [d["id"] for d in window]
        if self.llm_fn is not None:
            try:
                reply = self.llm_fn(self._prompt(query, window))
                return self._parse_permutation(reply, ids)
            except Exception:                          # noqa: BLE001
                pass
        ranked = self.fallback.rank(query, list(window), top_k=len(window))
        return [r["id"] for r in ranked]

    def rank(self, query: Any, docs: Any, top_k: int = 10
             ) -> List[Dict[str, Any]]:
        text = _check_query(query)
        rows = as_documents(docs)
        if not rows:
            return []
        if len(rows) <= self.window:
            order = self._window_order(text, rows)
        else:
            borda: Dict[str, float] = {d["id"]: 0.0 for d in rows}
            for start in range(0, len(rows), self.stride):
                window = rows[start:start + self.window]
                if len(window) < 2:
                    break
                for pos, doc_id in enumerate(self._window_order(text, window)):
                    borda[doc_id] = borda.get(doc_id, 0.0) + pos
            order = [doc_id for doc_id, _ in
                     sorted(borda.items(), key=lambda kv: (kv[1], kv[0]))]
        size = len(order)
        scores = {doc_id: round(1.0 - (pos / size), 6)
                  for pos, doc_id in enumerate(order)}
        return _ranked(scores, _top_k(top_k, size))


RANKER_REGISTRY: Dict[str, Callable[..., BaseRanker]] = {
    "bm25": BM25Ranker,
    "tfidf": TfIdfRanker,
    "overlap": OverlapRanker,
    "cross": CrossFeatureRanker,
    "colbert": ColBERTRanker,
    "rrf": RRFRanker,
    "cascade": CascadeRanker,
    "listwise": ListwiseRanker,
}


def make_ranker(name: Any = "bm25", **kwargs: Any) -> BaseRanker:
    key = str(name or "bm25").strip().casefold()
    if key not in RANKER_REGISTRY:
        raise ValueError(f"unknown ranker: {name}")
    return RANKER_REGISTRY[key](**kwargs)


def rankers() -> Dict[str, Any]:
    return {name: cls().info() for name, cls in RANKER_REGISTRY.items()}


# ---------------------------------------------------------------- normalizing
def normalize_scores(scores: Dict[str, float], mode: str = "none",
                     temperature: float = 1.0) -> Dict[str, float]:
    m = str(mode or "none").strip().casefold()
    if m not in NORMALIZATIONS:
        raise ValueError(f"unknown normalization: {mode}")
    if m == "none" or not scores:
        return dict(scores)
    values = list(scores.values())
    if m == "minmax":
        lo, hi = min(values), max(values)
        if hi - lo <= 1e-12:
            return {k: 1.0 for k in scores}
        return {k: (v - lo) / (hi - lo) for k, v in scores.items()}
    if m == "zscore":
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / len(values)
        std = math.sqrt(var)
        if std <= 1e-12:
            return {k: 0.0 for k in scores}
        return {k: (v - mean) / std for k, v in scores.items()}
    temp = max(1e-6, float(temperature))
    exps = {k: math.exp((v - max(values)) / temp) for k, v in scores.items()}
    total = sum(exps.values()) or 1.0
    return {k: v / total for k, v in exps.items()}


# ------------------------------------------------------------------- pipeline
class RerankPipeline:
    """Chained rankers with optional pruning, normalization and min_score."""

    def __init__(self, stages: Optional[Sequence[Any]] = None,
                 top_k: int = 10, min_score: Optional[float] = None,
                 normalize: str = "none", temperature: float = 1.0,
                 dedupe: bool = True):
        if stages is None:
            stages = [(OverlapRanker(), 50), (CrossFeatureRanker(), 20)]
        self.stages: List[Tuple[BaseRanker, Optional[int]]] = []
        for item in stages:
            if isinstance(item, (tuple, list)):
                ranker, keep = item
            else:
                ranker, keep = item, None
            if not isinstance(ranker, BaseRanker):
                raise ValueError("stage must be a BaseRanker instance")
            self.stages.append((ranker, None if keep is None else int(keep)))
        if not self.stages:
            raise ValueError("pipeline needs at least one stage")
        self.top_k = _top_k(top_k)
        self.min_score = None if min_score is None else float(min_score)
        self.normalize = str(normalize or "none").strip().casefold()
        if self.normalize not in NORMALIZATIONS:
            raise ValueError(f"unknown normalization: {normalize}")
        self.temperature = float(temperature)
        self.dedupe = bool(dedupe)

    def run(self, query: Any, docs: Any, top_k: Optional[int] = None
            ) -> Dict[str, Any]:
        text = _check_query(query)
        current = as_documents(docs)
        trace: List[Dict[str, Any]] = []
        final_scores: Dict[str, float] = {}
        for ranker, keep in self.stages:
            if not current:
                break
            rows = ranker.rank(text, current, top_k=len(current))
            keep_n = keep or len(rows)
            rows = rows[:max(1, min(int(keep_n), len(rows)))]
            by_id = {d["id"]: d for d in current}
            current = [{**by_id[r["id"]], "score": r["score"]}
                       for r in rows if r["id"] in by_id]
            final_scores = {r["id"]: r["score"] for r in rows}
            trace.append({"ranker": ranker.name, "in": len(by_id),
                          "out": len(current)})
        limit = _top_k(top_k if top_k is not None else self.top_k)
        scores = normalize_scores(final_scores, self.normalize,
                                  self.temperature) if self.normalize != "none" \
            else final_scores
        rows = _ranked({k: float(v) for k, v in scores.items()}, limit)
        by_id = {d["id"]: d for d in current}
        results = []
        for row in rows:
            if self.min_score is not None and row["score"] < self.min_score:
                continue
            doc = by_id.get(row["id"]) or {}
            results.append({
                "id": row["id"], "score": row["score"],
                "text": str(doc.get("text", ""))[:500],
                "meta": doc.get("meta") or {},
                "stage": self.stages[-1][0].name if self.stages else "",
            })
        return {"query": text, "results": results, "trace": trace,
                "docs_in": len(as_documents(docs)), "returned": len(results),
                "normalize": self.normalize}

    def info(self) -> Dict[str, Any]:
        return {"stages": [{"ranker": r.name, "keep": k}
                           for r, k in self.stages],
                "top_k": self.top_k, "min_score": self.min_score,
                "normalize": self.normalize}


# ------------------------------------------------------------- rank metrics
def _parse_metric(spec: str) -> Tuple[str, int]:
    raw = str(spec or "").strip().casefold()
    if "@" in raw:
        name, _, k = raw.partition("@")
        return name.strip(), _top_k(k or 10)
    return raw, 10


def dcg(gains: Sequence[float]) -> float:
    return sum((2.0 ** g - 1.0) / math.log2(i + 2.0)
               for i, g in enumerate(gains))


def ndcg_at_k(ranked: Sequence[str], qrels: Dict[str, float], k: int = 10
              ) -> float:
    gains = [float(qrels.get(d, 0.0)) for d in list(ranked)[:k]]
    ideal = sorted((float(v) for v in qrels.values()), reverse=True)[:k]
    best = dcg(ideal)
    return (dcg(gains) / best) if best > 0 else 0.0


def mrr_at_k(ranked: Sequence[str], qrels: Dict[str, float], k: int = 10
             ) -> float:
    for pos, doc_id in enumerate(list(ranked)[:k]):
        if float(qrels.get(doc_id, 0.0)) > 0:
            return 1.0 / (pos + 1)
    return 0.0


def map_at_k(ranked: Sequence[str], qrels: Dict[str, float], k: int = 10
             ) -> float:
    hits = 0
    total = 0.0
    relevant = sum(1 for v in qrels.values() if float(v) > 0)
    if not relevant:
        return 0.0
    for pos, doc_id in enumerate(list(ranked)[:k]):
        if float(qrels.get(doc_id, 0.0)) > 0:
            hits += 1
            total += hits / (pos + 1)
    return total / min(relevant, k)


def precision_at_k(ranked: Sequence[str], qrels: Dict[str, float],
                   k: int = 10) -> float:
    rows = list(ranked)[:k]
    if not rows:
        return 0.0
    return sum(1 for d in rows if float(qrels.get(d, 0.0)) > 0) / len(rows)


def recall_at_k(ranked: Sequence[str], qrels: Dict[str, float],
                k: int = 10) -> float:
    relevant = sum(1 for v in qrels.values() if float(v) > 0)
    if not relevant:
        return 0.0
    got = sum(1 for d in list(ranked)[:k] if float(qrels.get(d, 0.0)) > 0)
    return got / relevant


def hit_at_k(ranked: Sequence[str], qrels: Dict[str, float], k: int = 10
             ) -> float:
    return 1.0 if any(float(qrels.get(d, 0.0)) > 0
                      for d in list(ranked)[:k]) else 0.0


_METRIC_FUNCS = {
    "ndcg": ndcg_at_k, "mrr": mrr_at_k, "map": map_at_k,
    "precision": precision_at_k, "recall": recall_at_k, "hit": hit_at_k,
}


def _result_ids(value: Any) -> List[str]:
    ids: List[str] = []
    for row in value or []:
        if isinstance(row, dict):
            doc_id = row.get("id") or row.get("doc_id")
        elif isinstance(row, (tuple, list)):
            doc_id = row[0] if row else None
        else:
            doc_id = row
        if doc_id is not None:
            ids.append(str(doc_id))
    return ids


def evaluate(qrels: Dict[str, Any], results: Dict[str, Any],
             metrics: Optional[Sequence[str]] = None) -> Dict[str, Any]:
    """qrels: {qid: {docid: rel}}; results: {qid: [ids] | [(id, score)]}."""
    if not isinstance(qrels, dict) or not isinstance(results, dict):
        raise ValueError("qrels and results must be dicts")
    specs = list(metrics or ["ndcg@10", "mrr@10", "map@10"])
    parsed = {spec: _parse_metric(spec) for spec in specs}
    sums: Dict[str, float] = {spec: 0.0 for spec in specs}
    per_query: Dict[str, Dict[str, float]] = {}
    counted = 0
    for qid, rels in qrels.items():
        if not isinstance(rels, dict):
            raise ValueError("qrels values must be {docid: relevance} dicts")
        ranked = _result_ids(results.get(qid) or results.get(str(qid)))
        row: Dict[str, float] = {}
        for spec, (name, k) in parsed.items():
            func = _METRIC_FUNCS.get(name)
            if func is None:
                raise ValueError(f"unknown metric: {spec}")
            value = func(ranked, {str(k2): v for k2, v in rels.items()}, k)
            row[spec] = round(value, 6)
            sums[spec] += value
        per_query[str(qid)] = row
        counted += 1
    means = {spec: round(sums[spec] / counted, 6) if counted else 0.0
             for spec in specs}
    return {"queries": counted, "metrics": means, "per_query": per_query}


# ---------------------------------------------------------------------- store
def _blank_state() -> Dict[str, Any]:
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "collections": {}}


class RerankStore:
    def __init__(self, path: Optional[Any] = None):
        self.path = Path(path) if path else state_path()
        self.state = _blank_state()
        self.load()

    def load(self) -> "RerankStore":
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("state is not an object")
        except Exception:
            self.state = _blank_state()
            return self
        state = _blank_state()
        for name, blob in (data.get("collections") or {}).items():
            if not isinstance(blob, dict):
                continue
            state["collections"][str(name)] = {
                "docs": [d for d in (blob.get("docs") or [])
                         if isinstance(d, dict) and d.get("id")],
                "qrels": blob.get("qrels") or {},
                "created": blob.get("created") or _now(),
            }
        self.state = state
        return self

    def save(self) -> str:
        _atomic_write(self.path,
                      json.dumps(self.state, ensure_ascii=False))
        return str(self.path)

    def create(self, name: str, docs: Any = None) -> Dict[str, Any]:
        key = str(name or "").strip()
        if not key or len(key) > 64 or any(c in key for c in "/\\\n\t"):
            raise ValueError("invalid collection name")
        if key in self.state["collections"]:
            raise ValueError(f"collection already exists: {key}")
        self.state["collections"][key] = {"docs": as_documents(docs),
                                          "qrels": {},
                                          "created": _now()}
        self.save()
        audit("create", collection=key,
              docs=len(self.state["collections"][key]["docs"]))
        return self.info(key)

    def get(self, name: str) -> Dict[str, Any]:
        key = str(name or "").strip()
        if key not in self.state["collections"]:
            raise KeyError(f"unknown collection: {key}")
        return self.state["collections"][key]

    def drop(self, name: str) -> bool:
        key = str(name or "").strip()
        ok = self.state["collections"].pop(key, None) is not None
        if ok:
            self.save()
            audit("drop", collection=key)
        return ok

    def add_docs(self, name: str, docs: Any) -> int:
        coll = self.get(name)
        existing = {d["id"] for d in coll["docs"]}
        added = 0
        for doc in as_documents(docs):
            if doc["id"] in existing:
                continue
            if len(coll["docs"]) >= MAX_DOCS:
                raise ValueError(f"document cap reached ({MAX_DOCS})")
            coll["docs"].append(doc)
            existing.add(doc["id"])
            added += 1
        if added:
            self.save()
            audit("add", collection=name, added=added, docs=len(coll["docs"]))
        return added

    def set_qrels(self, name: str, qrels: Dict[str, Any]) -> int:
        if not isinstance(qrels, dict):
            raise ValueError("qrels must be a dict")
        coll = self.get(name)
        coll["qrels"] = {str(q): {str(d): float(v) for d, v in (rels or {}).items()}
                         for q, rels in qrels.items()}
        self.save()
        audit("qrels", collection=name, queries=len(coll["qrels"]))
        return len(coll["qrels"])

    def info(self, name: str) -> Dict[str, Any]:
        coll = self.get(name)
        return {"name": name, "docs": len(coll["docs"]),
                "queries": len(coll["qrels"]), "created": coll.get("created")}

    def names(self) -> List[str]:
        return sorted(self.state["collections"])

    def stats(self) -> Dict[str, Any]:
        return {"version": VERSION, "license": LICENSE,
                "collections": {n: self.info(n) for n in self.names()},
                "state": str(self.path),
                "docs": sum(len(c["docs"]) for c in
                            self.state["collections"].values())}


_STORE: Optional[RerankStore] = None


def store() -> RerankStore:
    global _STORE
    with LOCK:
        if _STORE is None:
            _STORE = RerankStore()
        return _STORE


def reset_store(new: Optional[RerankStore] = None) -> RerankStore:
    global _STORE
    with LOCK:
        _STORE = new if new is not None else RerankStore()
        return _STORE


# --------------------------------------------------------------------- facade
def rerank(query: Any, docs: Any, ranker: str = "bm25", top_k: int = 5,
           **kwargs: Any) -> List[Dict[str, Any]]:
    """One-shot rerank with any registered ranker."""
    return make_ranker(ranker, **kwargs).rank(query, docs, top_k=top_k)


def fuse(ranked_lists: Sequence[Any], weights: Optional[Sequence[float]] = None,
         top_k: int = 10, k: int = 60) -> List[Dict[str, Any]]:
    return RRFRanker(k=k).fuse(ranked_lists, weights, top_k=top_k)


def search_collection(name: str, query: Any, ranker: str = "bm25",
                      top_k: int = 5, **kwargs: Any) -> Dict[str, Any]:
    coll = store().get(name)
    started = time.perf_counter()
    rows = make_ranker(ranker, **kwargs).rank(query, coll["docs"],
                                              top_k=_top_k(top_k))
    elapsed = (time.perf_counter() - started) * 1000.0
    texts = {d["id"]: d for d in coll["docs"]}
    for row in rows:
        doc = texts.get(row["id"]) or {}
        row["text"] = str(doc.get("text", ""))[:300]
        row["meta"] = doc.get("meta") or {}
    audit("run", collection=name, ranker=ranker, docs=len(coll["docs"]),
          returned=len(rows), ms=round(elapsed, 2))
    return {"collection": name, "ranker": ranker, "results": rows,
            "docs": len(coll["docs"]), "ms": round(elapsed, 3)}


# ----------------------------------------------------------------------- demo
_CORPUS = [
    ("d1", "Docker Desktop install karna hai to official installer download karo "
           "aur WSL2 backend enable karo."),
    ("d2", "Install Docker on Windows: download Docker Desktop, run the "
           "installer, enable WSL2, restart, then docker run hello-world."),
    ("d3", "Python list reverse karne ke liye slicing use karo: my_list[::-1]."),
    ("d4", "To reverse a string in Python use text[::-1] or ''.join(reversed(text))."),
    ("d5", "Vector database similarity search cosine distance par kaam karta hai."),
    ("d6", "FAISS HNSW index approximate nearest neighbour search ke liye use hota hai."),
    ("d7", "Reset password: settings > security > change password, phir email verify."),
    ("d8", "Kubernetes pod restart karne ke liye kubectl rollout restart deployment "
           "use karo."),
    ("d9", "BM25 keyword ranking ka classic algorithm hai jo term frequency aur "
           "document length ko balance karta hai."),
    ("d10", "Islamabad Pakistan ka capital hai."),
]

_QUERIES = {
    "q1": {"d2": 1, "d1": 1},
    "q2": {"d4": 2, "d3": 1},
    "q3": {"d6": 2, "d5": 1},
    "q4": {"d7": 1},
    "q5": {"d9": 1},
}

_QUERY_TEXT = {
    "q1": "how to install docker on windows",
    "q2": "reverse a string in python",
    "q3": "approximate nearest neighbour index for vectors",
    "q4": "reset my password",
    "q5": "bm25 ranking algorithm",
}


def demo(top_k: int = 5) -> Dict[str, Any]:
    """Measured ranking quality: har ranker + RRF fusion (nDCG@5 / MRR)."""
    docs = as_documents([{"id": i, "text": t} for i, t in _CORPUS])
    out: Dict[str, Any] = {"docs": len(docs), "queries": len(_QUERIES),
                           "rankers": {}, "fusion": {}}
    per_ranker: Dict[str, Dict[str, Dict[str, List[str]]]] = {}
    for name in ("bm25", "tfidf", "overlap", "cross", "colbert", "rrf",
                 "cascade", "listwise"):
        ranker = make_ranker(name)
        results: Dict[str, List[str]] = {}
        started = time.perf_counter()
        for qid, text in _QUERY_TEXT.items():
            rows = ranker.rank(text, docs, top_k=top_k)
            results[qid] = [r["id"] for r in rows]
        elapsed = (time.perf_counter() - started) * 1000.0
        score = evaluate(_QUERIES, results, ["ndcg@5", "mrr@5"])
        per_ranker[name] = results
        out["rankers"][name] = {**score["metrics"],
                                "ms_per_query": round(elapsed / len(_QUERIES), 3)}
    fused: Dict[str, List[str]] = {}
    for qid, text in _QUERY_TEXT.items():
        bm25 = BM25Ranker().rank(text, docs, top_k=len(docs))
        cross = CrossFeatureRanker().rank(text, docs, top_k=len(docs))
        fused[qid] = [r["id"] for r in
                      RRFRanker(k=10).fuse([bm25, cross], [1.0, 1.0], top_k=top_k)]
    score = evaluate(_QUERIES, fused, ["ndcg@5", "mrr@5"])
    out["fusion"] = {**score["metrics"], "rankers": ["bm25", "cross"]}
    best = max(out["rankers"].items(), key=lambda kv: kv[1]["ndcg@5"])
    out["best_ranker"] = best[0]
    out["best_ndcg@5"] = best[1]["ndcg@5"]
    return out


def bench(docs_count: int = 500, top_k: int = 5) -> Dict[str, Any]:
    """Latency per ranker at `docs_count` synthetic documents (measured)."""
    import random
    rng = random.Random(SEED)
    words = ("docker python vector index search ranking password security "
             "install windows linux server cache graph memory model agent "
             "retrieval quality latency token embedding cluster").split()
    docs = [{"id": f"b{i}",
             "text": " ".join(rng.choice(words) for _ in range(24))}
            for i in range(max(10, min(int(docs_count), MAX_DOCS)))]
    query = "docker install windows cache"
    out: Dict[str, Any] = {"docs": len(docs), "top_k": top_k, "rankers": {}}
    for name in ("bm25", "tfidf", "overlap", "cross", "colbert", "cascade",
                 "listwise", "rrf"):
        ranker = make_ranker(name)
        started = time.perf_counter()
        ranker.rank(query, docs, top_k=top_k)
        out["rankers"][name] = round((time.perf_counter() - started) * 1000.0, 3)
    return out


# ----------------------------------------------------------------------- tool
def check_view() -> str:
    view = store().stats()
    return (f"🎯 RERANKERS LAYER {VERSION} [{LICENSE}]\n"
            f"   rankers={len(RANKER_REGISTRY)} collections={len(view['collections'])} "
            f"docs={view['docs']}\n   {_USAGE}")


def _json_payload(text: str, default: Any = None) -> Any:
    raw = str(text or "").strip()
    if not raw:
        return default
    return json.loads(raw)


def tool_rerank(op: str = "check", collection: str = "", query: str = "",
                docs: str = "", ranker: str = "bm25", top_k: int = 5,
                payload: str = "", metrics: str = "", limit: int = 20,
                normalize: str = "none", min_score: float = -1.0) -> str:
    """Registry tool `rerank` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status", "help"):
            return check_view()
        if o == "stats":
            return json.dumps(store().stats(), indent=2,
                              ensure_ascii=False)[:12000]
        if o in ("rankers", "list_rankers"):
            return json.dumps(rankers(), indent=2, ensure_ascii=False)[:8000]
        if o in ("metrics", "list_metrics"):
            return json.dumps({"metrics": list(METRIC_NAMES),
                               "specs": ["ndcg@10", "mrr@10", "map@10",
                                         "precision@5", "recall@20",
                                         "hit@1"]}, ensure_ascii=False)
        if o in ("collections", "list"):
            return "✅ " + json.dumps(store().names(), ensure_ascii=False)
        if o == "create":
            return "✅ " + json.dumps(store().create(collection, []),
                                     ensure_ascii=False)
        if o == "add":
            raw = str(docs or payload or "").strip()
            if not raw:
                return "❌ rerank add needs docs (text or JSON)"
            items: Any = None
            if raw[0] in "[{":
                try:
                    loaded = json.loads(raw)
                except Exception:                 # noqa: BLE001
                    loaded = None
                if isinstance(loaded, list):
                    items = loaded
                elif isinstance(loaded, dict):
                    items = (loaded.get("docs") or loaded.get("entries")
                             or loaded.get("texts"))
            if not items:
                items = [raw]
            added = store().add_docs(collection, items)
            return f"✅ added={added} -> {collection}"
        if o == "drop":
            ok = store().drop(collection)
            audit("drop", collection=collection, ok=ok)
            return "✅ dropped " + collection if ok else \
                "❌ unknown collection " + collection
        if o == "show":
            coll = store().get(collection)
            rows = [{"id": d["id"], "text": d["text"][:300]}
                    for d in coll["docs"][:max(1, min(int(limit or 20), 200))]]
            return "✅ " + json.dumps({"name": collection, "docs": rows,
                                     "queries": len(coll["qrels"])},
                                    ensure_ascii=False)[:12000]
        if o in ("run", "search", "rerank"):
            if collection:
                res = search_collection(collection, query, ranker=ranker,
                                        top_k=top_k)
                return "✅ " + json.dumps(res, ensure_ascii=False)[:12000]
            items = _json_payload(docs or payload, None)
            if not isinstance(items, list) or not items:
                return "❌ rerank run needs docs (JSON list)"
            pipe = RerankPipeline(
                stages=[make_ranker(ranker), make_ranker("cross")],
                top_k=top_k, normalize=normalize,
                min_score=(None if float(min_score) < 0 else float(min_score)))
            return "✅ " + json.dumps(pipe.run(query, items),
                                     ensure_ascii=False)[:12000]
        if o == "fuse":
            data = _json_payload(payload or docs, None)
            if not isinstance(data, dict):
                return "❌ fuse needs JSON {lists: [...], weights: [...]}"
            rows = fuse(data.get("lists") or [], data.get("weights"),
                        top_k=top_k, k=int(data.get("k", 60)))
            return "✅ " + json.dumps(rows, ensure_ascii=False)
        if o == "eval":
            data = _json_payload(payload or docs, None)
            if not isinstance(data, dict):
                return "❌ eval needs JSON {qrels: {...}, results: {...}}"
            specs = [m.strip() for m in str(metrics or "").split(",") if m.strip()]
            out = evaluate(data.get("qrels") or {}, data.get("results") or {},
                           specs or None)
            return "✅ " + json.dumps(out, ensure_ascii=False)[:12000]
        if o == "qrels":
            data = _json_payload(payload or docs, {})
            if not isinstance(data, dict):
                return "❌ qrels needs a JSON object"
            return f"✅ queries={store().set_qrels(collection, data)}"
        if o == "demo":
            return "✅ " + json.dumps(demo(), indent=2,
                                     ensure_ascii=False)[:12000]
        if o == "bench":
            return "✅ " + json.dumps(bench(docs_count=int(top_k or 500)),
                                     ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(int(limit or 20))
            return "\n".join(rows) if rows else "🎯 rerank audit: khaali"
        if o == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:                       # noqa: BLE001
        return "❌ rerank %s: %s: %s" % (o, type(exc).__name__, str(exc)[:160])


def handle_rerank_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() not in ("rerank", "reranker"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    a = parts[2].strip() if len(parts) > 2 else ""
    rest = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status", "help"):
        return check_view()
    if sub in ("stats", "rankers", "metrics", "collections", "demo", "verify",
               "list"):
        if sub == "list" and a:
            return tool_rerank("show", collection=a)
        return tool_rerank("collections" if sub == "list" else sub)
    if sub == "create":
        return tool_rerank("create", collection=a)
    if sub == "add":
        return tool_rerank("add", collection=a, docs=rest)
    if sub == "show":
        return tool_rerank("show", collection=a)
    if sub == "drop":
        return tool_rerank("drop", collection=a)
    if sub in ("run", "search"):
        words = rest.split()
        ranker = words[-1] if words and words[-1] in RANKER_REGISTRY else ""
        query = " ".join(words[:-1] if ranker else words)
        return tool_rerank("run", collection=a, query=query,
                           ranker=ranker or "bm25")
    if sub == "score":
        return tool_rerank("run", docs=rest, query=a)
    if sub == "fuse":
        return tool_rerank("fuse", payload=rest or a)
    if sub == "eval":
        return tool_rerank("eval", payload=rest or a)
    if sub == "bench":
        return tool_rerank("bench", top_k=int(a) if a.isdigit() else 500)
    if sub == "audit":
        return tool_rerank("audit", limit=int(a) if a.isdigit() else 20)
    return "❌ " + _USAGE


def rerankers_get_info() -> Dict[str, Any]:
    """Discovery/registry info (stable shape used by integration audit)."""
    view = store().stats()
    return {"name": "rerankers_layer", "version": VERSION, "license": LICENSE,
            "source": SOURCE, "available": True,
            "rankers": list(RANKER_REGISTRY),
            "collections": len(view["collections"]), "docs": view["docs"],
            "capabilities": ["rankers", "rerank", "fuse", "evaluate",
                             "pipeline", "store", "demo", "bench"]}
