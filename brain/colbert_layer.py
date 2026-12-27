"""ColBERT Layer — brain/colbert_layer.py

Feature adopted: stanford-futuredata/ColBERT (**MIT**, LICENSE verbatim +
ORIGIN.md in `external/colbert/`). Gap-check: OKTIMAS ke paas dense embeddings
(#38) aur ANN indexes (#30) hain, par **late-interaction (token-level MaxSim)
retrieval** nahi thi — koi multi-vector document representation, koi PLAID
centroid pruning, koi residual compression nahi.

Native house port (stdlib-only, offline, deterministic seed):

  * wordpiece_lite()   — BERT-style greedy word/subword (`##`) tokenization
  * TokenEncoder       — deterministic signed blake2b token embeddings (L2)
  * ColBERT            — encode_query / encode_doc / maxsim / score / rerank
  * ColBERTIndex       — PLAID-style multi-stage search:
                         1) centroid interaction over all token vectors
                         2) prune to `nprobe` centroids (+ `ncells` per query
                            token, the PLAID pruning rule)
                         3) candidate docs from selected centroid lists
                         4) exact MaxSim rerank on `candidates` docs
  * ResidualCodec      — ColBERTv2-style residual quantization (centroid id +
                         per-dimension bit-packed residual codes)
  * evaluate_retrieval — recall@k, MRR, nDCG@k, exact-vs-approx agreement
  * JSON persistence + hash-chained redacted audit

Honest parity notes (docs/colbert_layer.md):
  * Upstream uses a BERT checkpoint; yahan deterministic hashed token vectors
    hain (no weights, no GPU, no download). Semantics (MaxSim, PLAID pruning,
    residual compression, query augmentation) port kiye gaye hain, model
    quality nahi.
  * Query augmentation upstream `[MASK]` pad + learned embeddings se hoti hai;
    yahan `augment_query()` deterministic `[mask]` tokens add karta hai jo
    MaxSim mein participate karte hain (documented, off by default).
  * No GPU kernels, no `colbert-ai` package, no network call.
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
    from brain.faiss_layer import dot, kmeans, l2sq
except Exception:                           # pragma: no cover - direct run
    from faiss_layer import dot, kmeans, l2sq

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/stanford-futuredata/ColBERT"
LICENSE = "MIT"
SEED = 1337

MAX_DIM = 512
MAX_TOKENS = 512
MAX_K = 200
MAX_CENTROIDS = 4096

_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "colbert_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "colbert_audit.jsonl"

_USAGE = (
    "colbert: check | stats | index <docs separated by ||> | "
    "search <query> [k] | rerank <query> <doc||doc> | encode <text> | "
    "maxsim <query> <doc> | eval <query||query> [k] | demo | bench | "
    "audit [n] | verify | reset"
)


# ------------------------------------------------------------------ plumbing
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_COLBERT_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_COLBERT_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _sha(text: str) -> str:
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


_AUDIT_LOCK = threading.Lock()


def audit(event: str, **fields: Any) -> Dict[str, Any]:
    """Append-only hash chain; token vectors / raw text kabhi log nahi hotay."""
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


# ------------------------------------------------------------------- config
class ColBERTConfig:
    """Upstream ColBERTConfig subset (local, deterministic defaults)."""

    def __init__(self, dim: int = 32, doc_maxlen: int = 180,
                 query_maxlen: int = 32, nbits: int = 2,
                 ncells: int = 4, nprobe: int = 2, num_centroids: int = 16,
                 candidates: int = 0, seed: int = SEED, augment: bool = False,
                 kmeans_iters: int = 10):
        self.dim = max(4, min(int(dim), MAX_DIM))
        self.doc_maxlen = max(1, min(int(doc_maxlen), MAX_TOKENS))
        self.query_maxlen = max(1, min(int(query_maxlen), MAX_TOKENS))
        self.nbits = max(1, min(int(nbits), 8))
        self.ncells = max(1, int(ncells))
        self.nprobe = max(1, int(nprobe))
        self.num_centroids = max(1, min(int(num_centroids), MAX_CENTROIDS))
        self.candidates = max(0, int(candidates))
        self.seed = int(seed)
        self.augment = bool(augment)
        self.kmeans_iters = max(2, min(int(kmeans_iters), 50))

    def to_dict(self) -> Dict[str, Any]:
        return dict(self.__dict__)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ColBERTConfig":
        return cls(**{k: v for k, v in (data or {}).items()
                      if k in cls().__dict__})


# --------------------------------------------------------------- tokenizer
def wordpiece_lite(text: Any, max_len: int = 64, subword: int = 4) -> List[str]:
    """BERT-ish greedy tokenization: short words whole, long words `##` split.

    Upstream uses the real WordPiece vocabulary; yahan deterministic rule hai
    taake token boundaries reproducible rahen aur koi vocab file na chahiye.
    """
    toks: List[str] = []
    for word in _WORD_RE.findall(str(text or "").lower()):
        if len(word) <= 7:
            toks.append(word)
        else:
            toks.append(word[:subword])
            rest = word[subword:]
            while rest:
                toks.append("##" + rest[:subword])
                rest = rest[subword:]
        if len(toks) >= max_len:
            break
    return toks[:max_len]


@lru_cache(maxsize=8192)
def _token_vector(token: str, dim: int) -> Tuple[float, ...]:
    """Signed hashing embedding: stable across runs, no model weights.

    blake2b digest cap 64 bytes hai, is liye dim chunks mein generate hota
    hai (512-dim tak supported, warna hashing ValueError deta).
    """
    raw = [0.0] * dim
    for salt in (0, 1, 2):
        for start in range(0, dim, 64):
            digest = hashlib.blake2b(f"{token}|{salt}|{start}".encode("utf-8"),
                                     digest_size=64).digest()
            for offset, byte in enumerate(digest):
                idx = start + offset
                if idx >= dim:
                    break
                sign = 1.0 if byte & 1 else -1.0
                raw[idx] += sign * (((byte >> 1) & 0x7F) / 127.0)
    norm = math.sqrt(sum(v * v for v in raw))
    if norm <= 0.0:
        return tuple([0.0] * dim)
    return tuple(v / norm for v in raw)


def encode_tokens(tokens: Sequence[str], dim: int = 32) -> List[List[float]]:
    return [list(_token_vector(tok, dim)) for tok in tokens]


# ---------------------------------------------------------------- maxsim
def maxsim(query_vectors: Sequence[Sequence[float]],
           doc_vectors: Sequence[Sequence[float]]) -> float:
    """Σ_i max_j q_i · d_j — ColBERT's late-interaction score."""
    if not query_vectors or not doc_vectors:
        return 0.0
    total = 0.0
    for qv in query_vectors:
        best = -math.inf
        for dv in doc_vectors:
            s = dot(qv, dv)
            if s > best:
                best = s
        total += best
    return total


class ColBERT:
    """Encoder + scorer (upstream `ColBERT`/`Checkpoint` facade)."""

    def __init__(self, config: Optional[ColBERTConfig] = None):
        self.config = config or ColBERTConfig()

    # ---- encoding
    def tokenize(self, text: Any, is_query: bool = False) -> List[str]:
        limit = self.config.query_maxlen if is_query else self.config.doc_maxlen
        toks = wordpiece_lite(text, limit)
        if is_query and self.config.augment:
            toks = toks + ["[mask]"] * min(4, limit - len(toks))
        return toks

    def encode(self, text: Any, is_query: bool = False) -> List[List[float]]:
        return encode_tokens(self.tokenize(text, is_query), self.config.dim)

    def encode_query(self, text: Any) -> List[List[float]]:
        return self.encode(text, True)

    def encode_doc(self, text: Any) -> List[List[float]]:
        return self.encode(text, False)

    # ---- scoring
    def score(self, query: Any, doc: Any) -> float:
        return maxsim(self.encode_query(query), self.encode_doc(doc))

    def score_pairs(self, pairs: Sequence[Sequence[Any]]) -> List[float]:
        return [self.score(p[0], p[1]) for p in pairs]

    def rerank(self, query: Any, docs: Sequence[Any],
               k: int = 5) -> List[Dict[str, Any]]:
        qv = self.encode_query(query)
        rows = []
        for pos, doc in enumerate(docs):
            text = doc.get("text", "") if isinstance(doc, dict) else str(doc)
            did = doc.get("id", str(pos)) if isinstance(doc, dict) else str(pos)
            rows.append({"id": did, "text": text,
                         "score": round(maxsim(qv, self.encode_doc(text)), 6)})
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        return rows[:max(1, min(int(k), MAX_K))]


# --------------------------------------------------------- residual codec
class ResidualCodec:
    """Centroid id + per-dimension bit-packed residual quantization."""

    def __init__(self, nbits: int = 2, seed: int = SEED):
        self.nbits = max(1, min(int(nbits), 8))
        self.levels = 2 ** self.nbits
        self.seed = int(seed)
        self.lo: List[float] = []
        self.hi: List[float] = []
        self.centroids: List[List[float]] = []
        self.trained = False

    def train(self, vectors: Sequence[Sequence[float]],
              centroids: Sequence[Sequence[float]]) -> "ResidualCodec":
        self.centroids = [list(c) for c in centroids]
        dim = len(vectors[0]) if vectors else (
            len(self.centroids[0]) if self.centroids else 0)
        residuals: List[List[float]] = []
        for vec in vectors:
            cid = self._nearest(vec)
            residuals.append([v - c for v, c in zip(vec, self.centroids[cid])])
        if not residuals:
            self.lo = [0.0] * dim
            self.hi = [0.0] * dim
            self.trained = True
            return self
        self.lo, self.hi = [], []
        for d in range(dim):
            col = [r[d] for r in residuals]
            lo, hi = min(col), max(col)
            if hi - lo <= 1e-12:
                hi = lo + 1e-9
            self.lo.append(lo)
            self.hi.append(hi)
        self.trained = True
        return self

    def _nearest(self, vector: Sequence[float]) -> int:
        best, best_d = 0, math.inf
        for i, c in enumerate(self.centroids):
            d = l2sq(vector, c)
            if d < best_d:
                best, best_d = i, d
        return best

    def compress(self, vector: Sequence[float]) -> Tuple[int, List[int]]:
        if not self.trained:
            raise ValueError("codec not trained")
        cid = self._nearest(vector)
        codes: List[int] = []
        for d, value in enumerate(vector):
            span = self.hi[d] - self.lo[d]
            ratio = (value - self.centroids[cid][d] - self.lo[d]) / span
            q = int(round(ratio * (self.levels - 1)))
            codes.append(max(0, min(self.levels - 1, q)))
        return cid, codes

    def decompress(self, cid: int, codes: Sequence[int]) -> List[float]:
        if not self.trained:
            raise ValueError("codec not trained")
        cent = self.centroids[int(cid) % len(self.centroids)]
        out: List[float] = []
        for d, code in enumerate(codes):
            span = self.hi[d] - self.lo[d]
            out.append(cent[d] + self.lo[d]
                       + (int(code) / (self.levels - 1)) * span)
        return out

    def bytes_per_token(self, dim: int) -> int:
        return 4 + int(math.ceil(dim * self.nbits / 8.0))

    def stats(self) -> Dict[str, Any]:
        return {"nbits": self.nbits, "levels": self.levels,
                "centroids": len(self.centroids), "trained": self.trained}


# ------------------------------------------------------------------ index
class ColBERTIndex:
    """PLAID-style multi-stage late-interaction index."""

    def __init__(self, config: Optional[ColBERTConfig] = None):
        self.config = config or ColBERTConfig()
        self.encoder = ColBERT(self.config)
        self.ids: List[str] = []
        self.metas: List[Dict[str, Any]] = []
        self.docs: List[str] = []
        self.doc_tokens: List[List[List[float]]] = []
        self.centroids: List[List[float]] = []
        self.centroid_lists: List[List[Tuple[int, int]]] = []
        self.codec: Optional[ResidualCodec] = None
        self.codes: List[List[Tuple[int, List[int]]]] = []

    # ---- build
    def build(self, docs: Sequence[Any], ids: Optional[Sequence[str]] = None,
              metas: Optional[Sequence[Dict[str, Any]]] = None,
              compress: bool = False) -> Dict[str, Any]:
        texts: List[str] = []
        for doc in docs:
            if isinstance(doc, dict):
                texts.append(str(doc.get("text", "")))
            else:
                texts.append(str(doc))
        if ids is None:
            ids = [str(doc.get("id")) if isinstance(doc, dict)
                   and doc.get("id") is not None else f"d{i:05d}"
                   for i, doc in enumerate(docs)]
        ids = [str(i) for i in ids]
        if len(ids) != len(texts):
            raise ValueError("ids and docs length mismatch")
        metas = list(metas or [{} for _ in texts])
        if len(metas) != len(texts):
            raise ValueError("metas and docs length mismatch")

        self.ids = ids
        self.metas = [dict(m) for m in metas]
        self.docs = texts
        self.doc_tokens = [self.encoder.encode_doc(t) for t in texts]
        self.centroids, self.centroid_lists = [], []
        self.codec, self.codes = None, []

        flat: List[List[float]] = []
        flat_pos: List[Tuple[int, int]] = []
        for d, tokens in enumerate(self.doc_tokens):
            for t, vec in enumerate(tokens):
                flat.append(vec)
                flat_pos.append((d, t))
        if flat:
            k = min(self.config.num_centroids, len(flat))
            centers, assign = kmeans(flat, k,
                                     iterations=self.config.kmeans_iters,
                                     seed=self.config.seed)
            self.centroids = centers
            self.centroid_lists = [[] for _ in centers]
            for pos, cid in zip(flat_pos, assign):
                self.centroid_lists[cid].append(pos)
        if compress and flat:
            self.codec = ResidualCodec(self.config.nbits, self.config.seed)
            self.codec.train(flat, self.centroids)
            self.codes = [[self.codec.compress(v) for v in tokens]
                          for tokens in self.doc_tokens]
        audit("build", docs=len(texts), tokens=len(flat),
              centroids=len(self.centroids), compressed=bool(self.codec))
        return self.stats()

    # ---- vectors (compressed or exact)
    def _doc_vectors(self, pos: int) -> List[List[float]]:
        if self.codec is not None:
            return [self.codec.decompress(cid, codes)
                    for cid, codes in self.codes[pos]]
        return self.doc_tokens[pos]

    # ---- search
    def _centroid_scores(self, qvecs: Sequence[Sequence[float]]
                         ) -> List[float]:
        return [max((dot(q, c) for q in qvecs), default=0.0)
                for c in self.centroids]

    def _prune(self, qvecs: Sequence[Sequence[float]],
               scores: Sequence[float], nprobe: Optional[int] = None,
               ncells: Optional[int] = None) -> List[int]:
        """Global top-`nprobe` centroids ∪ per-query-token top-`ncells`."""
        if not self.centroids:
            return []
        n_probe = max(1, min(int(nprobe or self.config.nprobe), len(scores)))
        n_cells = max(1, min(int(ncells or self.config.ncells), len(scores)))
        keep = set(sorted(range(len(scores)),
                          key=lambda c: (-scores[c], c))[:n_probe])
        for q in qvecs:                      # PLAID per-token pruning
            ranked = sorted(range(len(self.centroids)),
                            key=lambda c: (-dot(q, self.centroids[c]), c))
            keep.update(ranked[:n_cells])
        return sorted(keep, key=lambda c: (-scores[c], c))

    def search(self, query: Any, k: int = 10, nprobe: Optional[int] = None,
               ncells: Optional[int] = None,
               candidates: Optional[int] = None) -> List[Dict[str, Any]]:
        if not self.ids:
            return []
        qvecs = self.encoder.encode_query(query)
        if not qvecs:
            return []
        k = max(1, min(int(k or 1), MAX_K))
        width = int(candidates if candidates is not None
                    else (self.config.candidates or max(k * 10, 50)))
        cent_scores = self._centroid_scores(qvecs)
        probe = self._prune(qvecs, cent_scores, nprobe, ncells)
        cand_scores: Dict[int, float] = {}
        for cid in probe:
            score = cent_scores[cid]
            for doc_pos, _tok in self.centroid_lists[cid]:
                cand_scores[doc_pos] = cand_scores.get(doc_pos, 0.0) + score
        ranked_docs = sorted(cand_scores,
                             key=lambda d: (-cand_scores[d], d))[:width]
        if not ranked_docs:                          # tiny corpora / pruning miss
            ranked_docs = list(range(len(self.ids)))[:width]
        rows = []
        for doc_pos in ranked_docs:
            score = maxsim(qvecs, self._doc_vectors(doc_pos))
            rows.append({"id": self.ids[doc_pos], "score": round(score, 6),
                         "meta": dict(self.metas[doc_pos])})
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        audit("search", k=k, probed=len(probe), candidates=len(ranked_docs))
        return rows[:k]

    def search_exact(self, query: Any, k: int = 10) -> List[Dict[str, Any]]:
        """Brute-force MaxSim over every document (recall ground truth)."""
        qvecs = self.encoder.encode_query(query)
        rows = [{"id": self.ids[i],
                 "score": round(maxsim(qvecs, self._doc_vectors(i)), 6)}
                for i in range(len(self.ids))]
        rows.sort(key=lambda r: (-r["score"], r["id"]))
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def rerank(self, query: Any, k: int = 5) -> List[Dict[str, Any]]:
        return self.search_exact(query, k)

    # ---- stats / persistence
    def stats(self) -> Dict[str, Any]:
        tokens = sum(len(t) for t in self.doc_tokens)
        bytes_exact = tokens * self.config.dim * 8
        bytes_codec = (tokens * self.codec.bytes_per_token(self.config.dim)
                       if self.codec else bytes_exact)
        return {"docs": len(self.ids), "tokens": tokens,
                "dim": self.config.dim, "centroids": len(self.centroids),
                "compressed": bool(self.codec),
                "bytes_exact": bytes_exact, "bytes_stored": bytes_codec,
                "compression": round(bytes_exact / bytes_codec, 2)
                if bytes_codec else 1.0,
                "config": self.config.to_dict()}

    def to_dict(self) -> Dict[str, Any]:
        return {"version": VERSION, "config": self.config.to_dict(),
                "ids": list(self.ids), "docs": list(self.docs),
                "metas": [dict(m) for m in self.metas],
                "compressed": bool(self.codec)}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ColBERTIndex":
        idx = cls(ColBERTConfig.from_dict(data.get("config") or {}))
        idx.build(data.get("docs") or [], data.get("ids") or [],
                  data.get("metas") or [],
                  compress=bool(data.get("compressed")))
        return idx

    def save(self, path: Optional[Any] = None) -> str:
        target = Path(path) if path else state_path()
        _atomic_write(target, json.dumps(self.to_dict(), ensure_ascii=False))
        return str(target)

    @classmethod
    def load(cls, path: Optional[Any] = None) -> "ColBERTIndex":
        target = Path(path) if path else state_path()
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
        except Exception:
            return cls()
        return cls.from_dict(data)


def get_index() -> ColBERTIndex:
    return ColBERTIndex.load()


# -------------------------------------------------------------- evaluation
def evaluate_retrieval(index: ColBERTIndex, queries: Sequence[str],
                       qrels: Dict[str, Sequence[str]], k: int = 5
                       ) -> Dict[str, Any]:
    """recall@k, MRR, nDCG@k + approximate-vs-exact agreement."""
    recall_sum = 0.0
    mrr_sum = 0.0
    ndcg_sum = 0.0
    agreement = 0.0
    n = 0
    for query in queries:
        relevant = {str(x) for x in qrels.get(query, [])}
        if not relevant:
            continue
        n += 1
        hits = index.search(query, k)
        ids = [r["id"] for r in hits]
        exact_ids = [r["id"] for r in index.search_exact(query, k)]
        agreement += len(set(ids) & set(exact_ids)) / max(1, len(exact_ids))
        found = [i for i, rid in enumerate(ids) if rid in relevant]
        recall_sum += len(found) / max(1, len(relevant))
        mrr_sum += (1.0 / (found[0] + 1)) if found else 0.0
        dcg = sum(1.0 / math.log2(pos + 2) for pos in found)
        ideal = sum(1.0 / math.log2(pos + 2) for pos in range(min(len(relevant), k)))
        ndcg_sum += dcg / ideal if ideal else 0.0
    if n == 0:
        return {"queries": 0, "recall": 0.0, "mrr": 0.0, "ndcg": 0.0,
                "exact_agreement": 0.0}
    return {"queries": n, "k": k,
            "recall": round(recall_sum / n, 4),
            "mrr": round(mrr_sum / n, 4),
            "ndcg": round(ndcg_sum / n, 4),
            "exact_agreement": round(agreement / n, 4)}


# ------------------------------------------------------------------- demo
_DEMO_DOCS = [
    ("d1", "FAISS builds inverted file and HNSW vector indexes for search"),
    ("d2", "LanceDB stores columnar tables with versions and scalar indexes"),
    ("d3", "GraphRAG extracts entities and builds community reports"),
    ("d4", "GPTCache caches exact and semantic query responses"),
    ("d5", "LLMLingua compresses long prompts with token budgets"),
    ("d6", "Sentence transformers produce normalized sentence embeddings"),
]


def demo(seed: int = SEED) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    enc = ColBERT(ColBERTConfig(dim=24))
    toks = enc.tokenize("OKTIMAS vector search")
    check("tokenize", toks == ["oktimas", "vector", "search"], toks)

    qv = enc.encode_query("vector indexes for search")
    dv = enc.encode_doc("FAISS builds vector indexes for search")
    check("l2_normalized", all(abs(dot(v, v) - 1.0) < 1e-9 for v in qv + dv),
          round(dot(qv[0], qv[0]), 6))
    check("maxsim_positive", maxsim(qv, dv) > 0.0, round(maxsim(qv, dv), 4))
    check("maxsim_identity_ge_other",
          maxsim(qv, dv) >= maxsim(enc.encode_query("cache responses"), dv),
          [round(maxsim(enc.encode_query(t), dv), 4)
           for t in ("vector indexes for search", "cache responses")])

    idx = ColBERTIndex(ColBERTConfig(dim=24, num_centroids=4, nprobe=3,
                                     ncells=4))
    stats = idx.build([{"id": i, "text": t} for i, t in _DEMO_DOCS])
    check("build_docs", stats["docs"] == 6, stats["docs"])
    check("centroids_created", stats["centroids"] > 0, stats["centroids"])

    hits = idx.search("vector indexes for search", 2)
    check("search_top1", hits[0]["id"] == "d1", hits[0]["id"])
    exact = idx.search_exact("vector indexes for search", 2)
    check("approx_matches_exact", hits[0]["id"] == exact[0]["id"],
          [hits[0]["id"], exact[0]["id"]])

    ev = evaluate_retrieval(idx, ["vector indexes", "community reports"],
                            {"vector indexes": ["d1", "d2"],
                             "community reports": ["d3"]}, k=3)
    check("eval_recall", ev["recall"] >= 0.75, ev["recall"])
    check("eval_ndcg_range", 0.0 <= ev["ndcg"] <= 1.0, ev["ndcg"])

    comp = ColBERTIndex(ColBERTConfig(dim=24, num_centroids=4, nbits=2))
    comp.build([{"id": i, "text": t} for i, t in _DEMO_DOCS], compress=True)
    cstats = comp.stats()
    check("compression_active", cstats["compressed"], cstats["compressed"])
    check("compression_ratio", cstats["compression"] > 1.5,
          cstats["compression"])
    chits = comp.search("columnar tables versions", 1)
    check("compressed_search", chits[0]["id"] == "d2", chits[0]["id"])

    reranked = enc.rerank("prompt compression budgets",
                          [t for _, t in _DEMO_DOCS], 1)
    check("rerank", "LLMLingua" in reranked[0]["text"], reranked[0]["id"])

    roundtrip = ColBERTIndex.from_dict(idx.to_dict())
    check("persistence", roundtrip.search("community reports", 1)[0]["id"]
          == "d3", roundtrip.stats()["docs"])
    check("audit_chain", verify_audit()["ok"], verify_audit()["entries"])

    return {"checks": checks,
            "passed": sum(1 for c in checks if c["ok"]),
            "total": len(checks), "ok": all(c["ok"] for c in checks)}


# ------------------------------------------------------------------ bench
def bench(n: int = 120, dim: int = 32, k: int = 5, seed: int = SEED
          ) -> Dict[str, Any]:
    import random
    rng = random.Random(seed)
    vocab = ("agent vector index table version search graph cache prompt "
             "rerank sandbox memory columnar residual centroid late "
             "interaction pruning document token embedding").split()
    docs = []
    for i in range(n):
        words = [rng.choice(vocab) for _ in range(12)]
        words.insert(rng.randrange(len(words)), f"tag{i % 16}")
        docs.append({"id": f"b{i:05d}", "text": " ".join(words)})
    idx = ColBERTIndex(ColBERTConfig(dim=dim, num_centroids=min(8, n // 4),
                                     nprobe=4, ncells=4))
    t0 = time.perf_counter()
    stats = idx.build(docs)
    out: Dict[str, Any] = {"n": n, "dim": dim,
                           "build_ms": round((time.perf_counter() - t0) * 1000, 2),
                           "tokens": stats["tokens"],
                           "centroids": stats["centroids"]}
    queries = [" ".join(rng.choice(vocab) for _ in range(4)) for _ in range(5)]

    t0 = time.perf_counter()
    for q in queries:
        idx.search(q, k)
    out["search_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    t0 = time.perf_counter()
    for q in queries:
        idx.search_exact(q, k)
    out["exact_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    t0 = time.perf_counter()
    comp = ColBERTIndex(ColBERTConfig(dim=dim, num_centroids=min(8, n // 4),
                                      nbits=2))
    comp.build(docs, compress=True)
    out["compress_build_ms"] = round((time.perf_counter() - t0) * 1000, 2)
    out["compression"] = comp.stats()["compression"]

    t0 = time.perf_counter()
    for q in queries:
        comp.search(q, k)
    out["compressed_search_ms"] = round(
        (time.perf_counter() - t0) * 1000 / len(queries), 2)
    return out


# ------------------------------------------------------------------- tool
def stats_view() -> str:
    idx = get_index()
    s = idx.stats()
    return (f"🧬 COLBERT LAYER {VERSION} [{LICENSE}]\n"
            f"   docs={s['docs']} tokens={s['tokens']} dim={s['dim']} "
            f"centroids={s['centroids']} compressed={s['compressed']}\n"
            f"   state={state_path()}\n   {_USAGE}")


def tool_colbert(op: str = "check", docs: str = "", query: str = "",
                 doc: str = "", text: str = "", k: int = 5,
                 path: str = "", limit: int = 20) -> str:
    """Registry tool `colbert` — never raises."""
    action = str(op or "check").strip().casefold()
    try:
        if action in ("check", "status", "help"):
            return stats_view()
        if action == "stats":
            return "✅ " + json.dumps(get_index().stats(), ensure_ascii=False)
        if action == "index":
            items = [d.strip() for d in str(docs or "").split("||") if d.strip()]
            if not items:
                return "❌ index needs docs (`a || b || c`)"
            idx = ColBERTIndex()
            out = idx.build([{"id": f"d{i}", "text": t}
                             for i, t in enumerate(items)])
            idx.save(path or None)
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if action == "search":
            idx = get_index()
            rows = idx.search(query, int(k))
            return "✅ " + json.dumps(rows, ensure_ascii=False)[:8000]
        if action == "rerank":
            items = [d.strip() for d in str(doc or "").split("||") if d.strip()]
            rows = ColBERT().rerank(query, items, int(k))
            return "✅ " + json.dumps(rows, ensure_ascii=False)[:8000]
        if action == "encode":
            enc = ColBERT()
            vecs = enc.encode_query(text or query)
            return "✅ " + json.dumps({"tokens": len(vecs), "dim": len(vecs[0])
                                       if vecs else 0,
                                       "vectors": vecs[:2]}, ensure_ascii=False)
        if action == "maxsim":
            return "✅ " + json.dumps({"score": round(
                ColBERT().score(query, doc or text), 6)}, ensure_ascii=False)
        if action == "eval":
            idx = get_index()
            queries = [q.strip() for q in str(query or "").split("||")
                       if q.strip()]
            qrels = {}
            for q in queries:
                ids = [r["id"] for r in idx.search_exact(q, 1)]
                qrels[q] = ids
            out = evaluate_retrieval(idx, queries, qrels, int(k))
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if action == "demo":
            return "✅ " + json.dumps(demo(), ensure_ascii=False)[:8000]
        if action == "bench":
            return "✅ " + json.dumps(bench(), ensure_ascii=False)[:8000]
        if action == "audit":
            target = audit_path()
            if not target.exists():
                return "🧬 colbert audit: khaali"
            lines = target.read_text(encoding="utf-8").splitlines()
            return "\n".join(lines[-max(1, min(int(limit), 200)):])
        if action == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        if action == "reset":
            ColBERTIndex().save(path or None)
            audit("reset")
            return "✅ colbert index reset"
        return "❌ " + _USAGE
    except Exception as exc:                    # noqa: BLE001
        return "❌ colbert %s: %s: %s" % (action, type(exc).__name__,
                                          str(exc)[:160])


def colbert_get_info() -> Dict[str, Any]:
    return {"name": "colbert", "version": VERSION, "license": LICENSE,
            "upstream": "stanford-futuredata/ColBERT",
            "features": ["wordpiece_lite", "token_embeddings", "maxsim",
                         "plaid_pruning", "centroid_interaction",
                         "residual_compression", "rerank", "evaluate",
                         "save/load"],
            "routes": ["colbert", "colbertv2", "late_interaction"]}


def handle_colbert_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    if not t:
        return None
    head, _, rest = t.partition(" ")
    if head.casefold() not in ("colbert", "colbertv2", "late_interaction"):
        return None
    if not rest.strip():
        return tool_colbert("check")
    sub, _, tail = rest.partition(" ")
    sub = sub.casefold()
    audit("command", sub=sub)
    if sub in ("check", "status", "help", "stats", "demo", "bench", "verify",
               "reset"):
        return tool_colbert(sub)
    if sub == "index":
        return tool_colbert("index", docs=tail)
    if sub == "search":
        query, _, kk = tail.rpartition(" ")
        if kk.isdigit():
            return tool_colbert("search", query=query, k=int(kk))
        return tool_colbert("search", query=tail)
    if sub == "rerank":
        query, _, doc = tail.partition("|")
        return tool_colbert("rerank", query=query.strip(), doc=doc)
    if sub == "encode":
        return tool_colbert("encode", text=tail)
    if sub == "maxsim":
        query, _, doc = tail.partition("|")
        return tool_colbert("maxsim", query=query.strip(), doc=doc)
    if sub == "eval":
        return tool_colbert("eval", query=tail)
    if sub == "audit":
        return tool_colbert("audit", limit=int(tail) if tail.isdigit() else 20)
    return "❌ " + _USAGE


if __name__ == "__main__":                       # pragma: no cover
    print(stats_view())
