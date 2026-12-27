"""Sentence-Transformers Layer — native embedding models for OKTIMAS.

Port of UKPLab/sentence-transformers (Apache-2.0) *architecture* — encode /
prompt / pool / truncate / similarity / evaluate / fine-tune — implemented in
pure stdlib so koi model download, koi torch, koi GPU, koi API key nahi chahiye.

Kya milta hai
-------------
* `HashingEncoder`  — signed feature hashing over word / bigram / char-ngram
  features, sublinear TF, corpus IDF, optional SIF weighting (Arora et al.),
  corpus mean-centering, L2 normalisation. Deterministic (blake2b, seeded).
* `PooledEncoder`   — token-level embedder + pooling (mean / cls / max /
  weighted-mean) — i.e. sentence-transformers ka pooling module bina weights.
* `SentenceTransformer` — `encode()`, `encode_query()`, `encode_document()`,
  `prompt` / `prompt_name`, `truncate_dim` (Matryoshka), `similarity()`,
  `similarity_pairwise()`, `similarity_matrix()`, `tokenize()`, `save()/load()`.
* `MODEL_CARDS` / `load_model()` — 4 deterministic model cards.
* `semantic_search`, `paraphrase_mining` — `util.semantic_search` parity.
* Evaluation — `EmbeddingSimilarityEvaluator` (Spearman), `TripletEvaluator`
  (accuracy), `BinaryClassificationEvaluator` (AP), `evaluate()`.
* `TripletAdapter` — triplet-margin fine-tuning over a *diagonal* metric (pure
  Python SGD) — "fit()" parity without stealing anyone's weights.
* `EmbeddingStore` — JSON-backed vector store with cosine search + optional
  FAISS bridge (`brain/faiss_layer.py`).
* `tool_st_embed` + `st_embed` command router + stats + redacted audit.

Honest limits (docs/llmlingua_layer.md style):
1. Ye **pretrained neural weights nahi** hain — 384-d ki semantic quality
   MiniLM jaisi nahi hogi; lexical+subword+IDF+SIF signal hai.
2. Benchmarks upstream ke MTEB numbers se compare nahi kiye ja sakte.
3. `convert_to="np"` numpy optional hai (na ho to clear error).
4. Koi training data / GPU; `TripletAdapter` sirf diagonal reweighting.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
import threading
import time
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
LICENSE = "Apache-2.0 (UKPLab/sentence-transformers)"
MAX_INPUT_CHARS = 200_000

_DEFAULT_MODEL = "oktimas-base-l12-h384"

def _state_path() -> Path:
    """Runtime env override (import-time lock nahi)."""
    return Path(os.environ.get("OKTIMAS_ST_EMBED_STATE")
                or (Path("brain") / "st_embed_state.json"))


def _audit_path() -> Path:
    return Path(os.environ.get("OKTIMAS_ST_EMBED_AUDIT")
                or (Path("brain") / "st_embed_audit.jsonl"))

_LOCK = threading.RLock()
_AUDIT_CACHE: Dict[str, Any] = {"offset": 0, "prev": "0" * 64, "size": -1}

_WORD_RE = re.compile(r"[^\W_]+(?:['\u2019][^\W_]+)?", re.UNICODE)


# ---------------------------------------------------------------------------
# Text utilities
# ---------------------------------------------------------------------------

def normalize_text(text: Any) -> str:
    """NFKC + casefold + accent strip + whitespace collapse."""
    raw = str(text or "")[:MAX_INPUT_CHARS]
    raw = unicodedata.normalize("NFKC", raw).casefold()
    raw = "".join(ch for ch in unicodedata.normalize("NFKD", raw)
                  if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", raw).strip()


def tokenize_words(text: Any) -> List[str]:
    """Unicode word tokens (Urdu/Arabic bhi)."""
    return _WORD_RE.findall(normalize_text(text))


@lru_cache(maxsize=50_000)
def _char_ngrams_cached(word: str, n_min: int, n_max: int) -> Tuple[str, ...]:
    padded = f"<{word}>"
    out: List[str] = []
    for n in range(n_min, n_max + 1):
        if len(padded) < n:
            continue
        out.extend(padded[i:i + n] for i in range(len(padded) - n + 1))
    return tuple(out)


def char_ngrams(word: str, n_min: int = 3, n_max: int = 5) -> List[str]:
    """Boundary-marked character n-grams (subword signal, LRU-cached)."""
    return list(_char_ngrams_cached(str(word), int(n_min), int(n_max)))


def featurize(text: Any, *, use_word: bool = True, use_bigram: bool = True,
              use_char: bool = True) -> List[Tuple[str, float]]:
    """(feature, weight) pairs — word / bigram / char-ngram."""
    words = tokenize_words(text)
    feats: List[Tuple[str, float]] = []
    if use_word:
        feats.extend((f"w:{w}", 1.0) for w in words)
    if use_bigram:
        feats.extend((f"b:{a}_{b}", 0.5) for a, b in zip(words, words[1:]))
    if use_char:
        feats.extend((f"c:{g}", 0.35) for w in words for g in char_ngrams(w))
    return feats


def _bucket(feature: str, dim: int, seed: int) -> Tuple[int, float]:
    digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8,
                             key=seed.to_bytes(8, "little", signed=False)).digest()
    value = int.from_bytes(digest, "little")
    return value % dim, (1.0 if (value >> 63) & 1 else -1.0)


# ---------------------------------------------------------------------------
# Vectors
# ---------------------------------------------------------------------------

def dot(a: Sequence[float], b: Sequence[float]) -> float:
    n = min(len(a), len(b))
    return float(sum(a[i] * b[i] for i in range(n)))


def norm(a: Sequence[float]) -> float:
    return math.sqrt(float(sum(x * x for x in a)))


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    na, nb = norm(a), norm(b)
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot(a, b) / (na * nb)


def euclidean(a: Sequence[float], b: Sequence[float]) -> float:
    n = min(len(a), len(b))
    return math.sqrt(float(sum((a[i] - b[i]) ** 2 for i in range(n))))


def unit_norm(vec: Sequence[float]) -> List[float]:
    total = 0.0
    for x in vec:
        total += x * x
    if total <= 0.0:
        return [0.0] * len(vec)
    inv = 1.0 / math.sqrt(total)
    return [x * inv for x in vec]


def mean_center(vectors: Sequence[Sequence[float]]) -> List[List[float]]:
    """All-but-the-top lite: corpus mean subtract (real ST whitening step 1)."""
    rows = [list(v) for v in vectors]
    if not rows:
        return []
    dim = len(rows[0])
    mean = [sum(r[i] for r in rows) / len(rows) for i in range(dim)]
    return [[r[i] - mean[i] for i in range(dim)] for r in rows]


def truncate(vec: Sequence[float], dim: int) -> List[float]:
    """Matryoshka truncation — ST truncates then re-normalises."""
    d = max(1, min(int(dim), len(vec)))
    return unit_norm(vec[:d])


def pool(vectors: Sequence[Sequence[float]], mode: str = "mean",
         weights: Optional[Sequence[float]] = None) -> List[float]:
    """mean | cls | max | weighted-mean pooling over token vectors."""
    if not vectors:
        return []
    dim = len(vectors[0])
    key = (mode or "mean").lower()
    if key == "cls":
        return list(vectors[0])
    if key == "max":
        return [max(v[i] for v in vectors) for i in range(dim)]
    if key in ("weighted", "weighted-mean", "weighted_mean"):
        if not weights:
            return pool(vectors, "mean")
        total = float(sum(weights)) or 1.0
        return [sum(v[i] * w for v, w in zip(vectors, weights)) / total
                for i in range(dim)]
    return [sum(v[i] for v in vectors) / len(vectors) for i in range(dim)]


# ---------------------------------------------------------------------------
# Encoders
# ---------------------------------------------------------------------------

class HashingEncoder:
    """Deterministic signed-hashing sentence encoder."""

    name = "hashing"

    def __init__(self, dim: int = 384, seed: int = 42, *, use_word: bool = True,
                 use_bigram: bool = True, use_char: bool = True,
                 idf: bool = True, sif: bool = False, sif_a: float = 1e-3,
                 sublinear_tf: bool = True, normalize: bool = True,
                 center: bool = False) -> None:
        self.dim = max(8, int(dim))
        self.seed = int(seed)
        self.use_word = bool(use_word)
        self.use_bigram = bool(use_bigram)
        self.use_char = bool(use_char)
        self.idf = bool(idf)
        self.sif = bool(sif)
        self.sif_a = float(sif_a)
        self.sublinear_tf = bool(sublinear_tf)
        self.normalize = bool(normalize)
        self.center = bool(center)
        self.df: Dict[str, int] = {}
        self.word_freq: Dict[str, int] = {}
        self.total_words = 0
        self.n_docs = 0
        self.mean: Optional[List[float]] = None
        # feature -> (bucket, sign, idf*sif) — blake2b + log calls ek hi baar
        self._cache: Dict[str, Tuple[int, float, float]] = {}
        self._cache_cap = 200_000

    # -- fitting (corpus statistics) -------------------------------------
    def fit(self, corpus: Iterable[Any]) -> "HashingEncoder":
        df: Dict[str, int] = {}
        freq: Dict[str, int] = {}
        total = 0
        n = 0
        for text in corpus:
            n += 1
            words = tokenize_words(text)
            total += len(words)
            for w in words:
                freq[w] = freq.get(w, 0) + 1
            seen = set()
            for feats, w in featurize(text, use_word=self.use_word,
                                      use_bigram=self.use_bigram,
                                      use_char=self.use_char):
                if feats in seen:
                    continue
                seen.add(feats)
                df[feats] = df.get(feats, 0) + 1
        self.df, self.word_freq = df, freq
        self.total_words, self.n_docs = total, n
        self._cache = {}
        if self.center and n:
            self.mean = None
        return self

    def _idf(self, feature: str) -> float:
        if not self.idf or not self.df:
            return 1.0
        return math.log((1.0 + self.n_docs) / (1.0 + self.df.get(feature, 0))) + 1.0

    def _sif(self, feature: str) -> float:
        if not self.sif or not self.word_freq or not feature.startswith("w:"):
            return 1.0
        word = feature[2:]
        p = self.word_freq.get(word, 0) / float(self.total_words or 1)
        return self.sif_a / (self.sif_a + p)

    def encode(self, text: Any) -> List[float]:
        vec = [0.0] * self.dim
        cache = self._cache
        for feature, base in featurize(text, use_word=self.use_word,
                                       use_bigram=self.use_bigram,
                                       use_char=self.use_char):
            hit = cache.get(feature)
            if hit is None:
                idx, sign = _bucket(feature, self.dim, self.seed)
                hit = (idx, sign, self._idf(feature) * self._sif(feature))
                if len(cache) < self._cache_cap:
                    cache[feature] = hit
            idx, sign, mult = hit
            vec[idx] += sign * base * mult
        if self.sublinear_tf:
            vec = [math.copysign(1.0 + math.log1p(abs(v)), v) if v else 0.0
                   for v in vec]
        if self.mean is not None:
            vec = [v - m for v, m in zip(vec, self.mean)]
        return unit_norm(vec) if self.normalize else vec

    def set_center(self, vectors: Sequence[Sequence[float]]) -> "HashingEncoder":
        rows = mean_center(vectors)
        if rows:
            own = [list(v) for v in vectors]
            dim = len(own[0])
            self.mean = [sum(r[i] for r in own) / len(own) for i in range(dim)]
        return self


class PooledEncoder:
    """Token embedder + pooling head (sentence-transformers pooling parity)."""

    name = "pooled"

    def __init__(self, token_embedder: Callable[[str], Sequence[float]],
                 mode: str = "mean", dim: Optional[int] = None) -> None:
        if not callable(token_embedder):
            raise TypeError("token_embedder must be callable")
        self.token_embedder = token_embedder
        self.mode = mode
        self.dim = dim

    def encode(self, text: Any) -> List[float]:
        tokens = tokenize_words(text) or ["<empty>"]
        rows = [list(self.token_embedder(t)) for t in tokens]
        vec = pool(rows, self.mode)
        self.dim = self.dim or len(vec)
        return unit_norm(vec)


# ---------------------------------------------------------------------------
# Model cards
# ---------------------------------------------------------------------------

MODEL_CARDS: Dict[str, Dict[str, Any]] = {
    "oktimas-mini-l6-h256": {
        "dim": 256, "use_word": True, "use_bigram": True, "use_char": True,
        "idf": True, "sif": False, "max_seq_length": 128,
        "desc": "fast 256-d hashing encoder (mini profile)",
        "prompts": {"query": "query:", "passage": ""},
    },
    "oktimas-base-l12-h384": {
        "dim": 384, "use_word": True, "use_bigram": True, "use_char": True,
        "idf": True, "sif": False, "max_seq_length": 256,
        "desc": "default 384-d hashing encoder (base profile)",
        "prompts": {"query": "query:", "passage": ""},
    },
    "oktimas-sif-h512": {
        "dim": 512, "use_word": True, "use_bigram": True, "use_char": True,
        "idf": True, "sif": True, "max_seq_length": 256,
        "desc": "512-d SIF-weighted encoder (smooth inverse frequency)",
        "prompts": {"query": "query:", "passage": ""},
    },
    "oktimas-char-h128": {
        "dim": 128, "use_word": False, "use_bigram": False, "use_char": True,
        "idf": True, "sif": False, "max_seq_length": 192,
        "desc": "char-ngram only 128-d (typos / scripts / short codes)",
        "prompts": {"query": "", "passage": ""},
    },
}


# ---------------------------------------------------------------------------
# SentenceTransformer
# ---------------------------------------------------------------------------

class SentenceTransformer:
    """sentence-transformers API surface over a deterministic native encoder."""

    def __init__(self, model_name_or_path: str = _DEFAULT_MODEL,
                 corpus: Optional[Iterable[Any]] = None, *,
                 encoder: Optional[Any] = None, dim: Optional[int] = None,
                 seed: int = 42, prompts: Optional[Dict[str, str]] = None,
                 device: str = "cpu") -> None:
        self.model_name = str(model_name_or_path or _DEFAULT_MODEL)
        card = MODEL_CARDS.get(self.model_name, {})
        self.card = dict(card)
        self.device = "cpu"          # honest: koi GPU path nahi
        self.dim = int(dim or card.get("dim") or 384)
        self.max_seq_length = int(card.get("max_seq_length") or 256)
        self.prompts = dict(card.get("prompts") or {})
        if prompts:
            self.prompts.update(prompts)
        self.default_prompt_name: Optional[str] = None
        self.encoder = encoder or HashingEncoder(
            self.dim, seed,
            use_word=card.get("use_word", True),
            use_bigram=card.get("use_bigram", True),
            use_char=card.get("use_char", True),
            idf=card.get("idf", True),
            sif=card.get("sif", False))
        if corpus is not None:
            self.fit(corpus)

    # -- metadata --------------------------------------------------------
    def get_sentence_embedding_dimension(self) -> int:
        return int(self.dim)

    def get_max_seq_length(self) -> int:
        return int(self.max_seq_length)

    def __repr__(self) -> str:
        return (f"SentenceTransformer('{self.model_name}', dim={self.dim}, "
                f"encoder={getattr(self.encoder, 'name', 'custom')}, device='cpu')")

    # -- fitting ---------------------------------------------------------
    def fit(self, corpus: Iterable[Any]) -> "SentenceTransformer":
        rows = list(corpus)
        if hasattr(self.encoder, "fit"):
            self.encoder.fit(rows)
        return self

    # -- encoding --------------------------------------------------------
    def _prepare(self, text: Any, prompt_name: Optional[str] = None,
                 prompt: Optional[str] = None) -> str:
        out = str(text or "")
        pre = prompt
        if pre is None and prompt_name is None and self.default_prompt_name:
            prompt_name = self.default_prompt_name
        if pre is None and prompt_name:
            pre = self.prompts.get(prompt_name, "")
        return f"{pre} {out}".strip() if pre else out

    def encode(self, sentences: Any, batch_size: int = 32,
               normalize_embeddings: bool = True, convert_to: str = "list",
               truncate_dim: Optional[int] = None,
               prompt_name: Optional[str] = None, prompt: Optional[str] = None,
               show_progress_bar: bool = False) -> Any:
        single = isinstance(sentences, str)
        rows = [sentences] if single else list(sentences or [])
        vectors: List[List[float]] = []
        for text in rows:
            vec = list(self.encoder.encode(self._prepare(text, prompt_name, prompt)))
            if truncate_dim:
                vec = truncate(vec, int(truncate_dim))
            elif normalize_embeddings and not getattr(self.encoder, "normalize", False):
                vec = unit_norm(vec)
            vectors.append(vec)
            _bump("encoded", chars=min(len(str(text or "")), MAX_INPUT_CHARS))
        out: Any = vectors
        if convert_to in ("np", "numpy"):
            try:
                import numpy as _np            # noqa: F401
            except Exception as exc:           # noqa: BLE001
                raise ValueError(
                    "convert_to='np' requires numpy; use 'list'") from exc
            import numpy as _np
            out = _np.array(vectors, dtype="float32")
        elif convert_to in ("tensor", "pt"):
            raise ValueError("convert_to='tensor' unavailable (no torch) — use 'list'")
        elif convert_to not in ("list", None):
            raise ValueError(f"unknown convert_to: {convert_to!r}")
        return out[0] if single else out

    def encode_query(self, query: Any, **kwargs: Any) -> Any:
        kwargs.setdefault("prompt_name", "query")
        return self.encode(query, **kwargs)

    def encode_document(self, text: Any, **kwargs: Any) -> Any:
        kwargs.setdefault("prompt_name", "passage")
        return self.encode(text, **kwargs)

    def tokenize(self, text: Any) -> Dict[str, Any]:
        words = tokenize_words(text)
        return {"tokens": words, "ids": [abs(hash(w)) % 30000 for w in words],
                "n": len(words)}

    # -- similarity ------------------------------------------------------
    def similarity(self, a: Any, b: Any) -> float:
        ea = a if isinstance(a, list) else self.encode(a)
        eb = b if isinstance(b, list) else self.encode(b)
        return cosine(ea, eb)

    def similarity_pairwise(self, a: Any, b: Any) -> List[float]:
        la = a if isinstance(a, list) and a and isinstance(a[0], list) else self.encode(a)
        lb = b if isinstance(b, list) and b and isinstance(b[0], list) else self.encode(b)
        return [cosine(x, y) for x, y in zip(la, lb)]

    def similarity_matrix(self, texts: Sequence[Any]) -> List[List[float]]:
        vecs = [t if isinstance(t, list) else self.encode(t) for t in texts]
        return [[cosine(x, y) for y in vecs] for x in vecs]

    # -- persistence -----------------------------------------------------
    def save(self, path: str) -> str:
        payload = {"version": VERSION, "model_name": self.model_name,
                   "dim": self.dim, "prompts": self.prompts,
                   "max_seq_length": self.max_seq_length}
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(json.dumps(payload, indent=1), encoding="utf-8")
        tmp.replace(p)
        return str(p)

    @classmethod
    def load(cls, path: str) -> "SentenceTransformer":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(payload.get("model_name", _DEFAULT_MODEL),
                   dim=payload.get("dim"),
                   prompts=payload.get("prompts"))


def load_model(model_name: str = _DEFAULT_MODEL,
               corpus: Optional[Iterable[Any]] = None) -> SentenceTransformer:
    return SentenceTransformer(model_name, corpus)


# ---------------------------------------------------------------------------
# Search utilities (util.semantic_search / paraphrase_mining parity)
# ---------------------------------------------------------------------------

def semantic_search(query: Any, corpus: Sequence[Any],
                    model: Optional[SentenceTransformer] = None,
                    top_k: int = 5,
                    corpus_embeddings: Optional[Sequence[Sequence[float]]] = None
                    ) -> List[Dict[str, Any]]:
    mdl = model or SentenceTransformer()
    qv = mdl.encode(query)
    vecs = (corpus_embeddings if corpus_embeddings is not None
            else mdl.encode(list(corpus)))
    hits = []
    for i, doc in enumerate(corpus):
        hits.append({"corpus_id": i, "score": cosine(qv, vecs[i]),
                     "text": doc})
    hits.sort(key=lambda h: (-h["score"], h["corpus_id"]))
    return hits[:max(1, int(top_k))]


def paraphrase_mining(model: SentenceTransformer, sentences: Sequence[Any],
                      min_score: float = 0.6,
                      top_k: int = 100) -> List[List[Any]]:
    vecs = model.encode(list(sentences))
    pairs: List[List[Any]] = []
    n = len(vecs)
    for i in range(n):
        for j in range(i + 1, n):
            score = cosine(vecs[i], vecs[j])
            if score >= float(min_score):
                pairs.append([score, i, j])
    pairs.sort(key=lambda p: (-p[0], p[1], p[2]))
    return pairs[:max(1, int(top_k))]


# ---------------------------------------------------------------------------
# Metrics + evaluators
# ---------------------------------------------------------------------------

def _ranks(values: Sequence[float]) -> List[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(a: Sequence[float], b: Sequence[float]) -> float:
    if len(a) != len(b) or len(a) < 2:
        return 0.0
    return pearson(_ranks(a), _ranks(b))


def pearson(a: Sequence[float], b: Sequence[float]) -> float:
    n = min(len(a), len(b))
    if n < 2:
        return 0.0
    ma = sum(a[:n]) / n
    mb = sum(b[:n]) / n
    num = sum((a[i] - ma) * (b[i] - mb) for i in range(n))
    da = math.sqrt(sum((a[i] - ma) ** 2 for i in range(n)))
    db = math.sqrt(sum((b[i] - mb) ** 2 for i in range(n)))
    if da == 0.0 or db == 0.0:
        return 0.0
    return num / (da * db)


def average_precision(labels: Sequence[int], scores: Sequence[float]) -> float:
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    hits = 0
    total = 0.0
    positives = sum(1 for l in labels if l)
    if positives == 0:
        return 0.0
    for rank, idx in enumerate(order, start=1):
        if labels[idx]:
            hits += 1
            total += hits / rank
    return total / positives


class EmbeddingSimilarityEvaluator:
    """STS-style: Spearman + Pearson between predicted cosine and gold score."""

    def __init__(self, model: SentenceTransformer,
                 samples: Sequence[Tuple[Any, Any, float]]) -> None:
        self.model = model
        self.samples = list(samples)

    def __call__(self) -> Dict[str, Any]:
        pred = [self.model.similarity(a, b) for a, b, _ in self.samples]
        gold = [float(g) for _, _, g in self.samples]
        return {"spearman": round(spearman(pred, gold), 4),
                "pearson": round(pearson(pred, gold), 4),
                "n": len(self.samples)}


class TripletEvaluator:
    """Accuracy: cos(anchor, positive) > cos(anchor, negative)."""

    def __init__(self, model: SentenceTransformer,
                 samples: Sequence[Tuple[Any, Any, Any]]) -> None:
        self.model = model
        self.samples = list(samples)

    def __call__(self) -> Dict[str, Any]:
        ok = 0
        for anchor, pos, neg in self.samples:
            ea = self.model.encode(anchor)
            if cosine(ea, self.model.encode(pos)) > cosine(ea, self.model.encode(neg)):
                ok += 1
        n = len(self.samples) or 1
        return {"accuracy": round(ok / n, 4), "correct": ok, "n": len(self.samples)}


class BinaryClassificationEvaluator:
    """Average precision + accuracy at 0.5 over a similarity threshold."""

    def __init__(self, model: SentenceTransformer,
                 samples: Sequence[Tuple[Any, Any, int]]) -> None:
        self.model = model
        self.samples = list(samples)

    def __call__(self) -> Dict[str, Any]:
        scores = [self.model.similarity(a, b) for a, b, _ in self.samples]
        labels = [int(l) for _, _, l in self.samples]
        correct = sum(1 for s, l in zip(scores, labels) if (s >= 0.5) == bool(l))
        n = len(self.samples) or 1
        return {"ap": round(average_precision(labels, scores), 4),
                "accuracy@0.5": round(correct / n, 4), "n": len(self.samples)}


def evaluate(model: SentenceTransformer, task: Dict[str, Any]) -> Dict[str, Any]:
    kind = str(task.get("type") or "similarity").lower()
    samples = task.get("samples") or []
    if kind in ("similarity", "sts"):
        return EmbeddingSimilarityEvaluator(model, samples)()
    if kind in ("triplet", "triplets"):
        return TripletEvaluator(model, samples)()
    if kind in ("binary", "classification"):
        return BinaryClassificationEvaluator(model, samples)()
    raise ValueError(f"unknown task type: {kind!r}")


# ---------------------------------------------------------------------------
# Fine-tuning (diagonal metric learning — no neural weights)
# ---------------------------------------------------------------------------

class TripletAdapter:
    """Triplet-margin SGD over a diagonal metric `w` (pure Python).

    Ye "fine-tune" ka honest equivalent hai: pretrained transformer blocks
    nahi hain, is liye sirf per-dimension reweighting seekhi jaati hai.
    """

    def __init__(self, model: Optional[SentenceTransformer] = None,
                 lr: float = 0.05, margin: float = 0.15, epochs: int = 5) -> None:
        self.model = model or SentenceTransformer()
        self.lr = float(lr)
        self.margin = float(margin)
        self.epochs = max(1, int(epochs))
        self.w: List[float] = [1.0] * self.model.get_sentence_embedding_dimension()
        self.trained = False

    def _score(self, a: Sequence[float], b: Sequence[float]) -> float:
        return sum(self.w[i] * a[i] * b[i] for i in range(min(len(a), len(b))))

    def accuracy(self, triplets: Sequence[Tuple[Any, Any, Any]]) -> float:
        ok = 0
        for anchor, pos, neg in triplets:
            ea, ep, en = (self.model.encode(anchor), self.model.encode(pos),
                          self.model.encode(neg))
            if self._score(ea, ep) > self._score(ea, en):
                ok += 1
        return round(ok / (len(triplets) or 1), 4)

    def fit(self, triplets: Sequence[Tuple[Any, Any, Any]]) -> Dict[str, Any]:
        rows = list(triplets)
        before = self.accuracy(rows)
        for _ in range(self.epochs):
            for anchor, pos, neg in rows:
                ea, ep, en = (self.model.encode(anchor), self.model.encode(pos),
                              self.model.encode(neg))
                gap = self._score(ea, en) - self._score(ea, ep) + self.margin
                if gap <= 0:
                    continue
                for i in range(len(self.w)):
                    grad = ea[i] * ep[i] - ea[i] * en[i]
                    self.w[i] = min(5.0, max(0.2, self.w[i] + self.lr * grad))
        self.trained = True
        return {"before": before, "after": self.accuracy(rows),
                "epochs": self.epochs, "n": len(rows)}

    def transform(self, vec: Sequence[float]) -> List[float]:
        return unit_norm([v * w for v, w in zip(vec, self.w)])

    def encode(self, text: Any) -> List[float]:
        return self.transform(self.model.encode(text))


# ---------------------------------------------------------------------------
# Stats + audit
# ---------------------------------------------------------------------------

_STATS: Dict[str, Any] = {"runs": 0, "encoded": 0, "chars": 0,
                          "searches": 0, "hits": 0}
_STATS_LOCK = threading.Lock()
_LAST_SAVE = [0.0]


def _load_state() -> Dict[str, Any]:
    try:
        with open(_state_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:                                   # noqa: BLE001
        return {}


def _bump(field: str, chars: int = 0) -> None:
    with _STATS_LOCK:
        _STATS[field] = _STATS.get(field, 0) + 1
        if chars:
            _STATS["chars"] = _STATS.get("chars", 0) + int(chars)
    _persist_stats()


def _persist_stats(force: bool = False) -> None:
    now = time.time()
    if not force and now - _LAST_SAVE[0] < 2.0:
        return
    _LAST_SAVE[0] = now
    try:
        with _LOCK:
            data = _load_state()
            for key, value in _STATS.items():
                data[key] = max(int(data.get(key, 0) or 0), int(value or 0))
            data["updated_at"] = int(now)
            target = _state_path()
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = Path(str(target) + ".tmp")
            tmp.write_text(json.dumps(data, indent=1), encoding="utf-8")
            tmp.replace(target)
    except Exception:                                   # noqa: BLE001
        pass


def stats_view() -> Dict[str, Any]:
    with _STATS_LOCK:
        live = dict(_STATS)
    stored = _load_state()
    merged = {k: max(int(stored.get(k, 0) or 0), int(live.get(k, 0) or 0))
              for k in ("runs", "encoded", "chars", "searches", "hits")}
    return {"version": VERSION, "models": len(MODEL_CARDS),
            "state_path": str(_state_path()), **merged}


def reset_stats() -> Dict[str, Any]:
    with _STATS_LOCK:
        for key in list(_STATS):
            _STATS[key] = 0
    try:
        _state_path().unlink()
    except Exception:                                   # noqa: BLE001
        pass
    return {"ok": True}


def _audit(event: str, **fields: Any) -> None:
    try:
        safe = {}
        for key, value in fields.items():
            if key in ("text", "prompt", "query", "content"):
                safe[key] = f"<redacted:{len(str(value))}>"
            elif isinstance(value, str) and len(value) > 200:
                safe[key] = value[:200] + "…"
            else:
                safe[key] = value
        with _LOCK:                # prev read + write ek hi critical section
            prev = _AUDIT_CACHE.get("prev") or "0" * 64
            record = {"ts": int(time.time()), "event": str(event)[:64],
                      "prev": prev, **safe}
            blob = json.dumps(record, sort_keys=True, ensure_ascii=False)
            record["hash"] = hashlib.sha256(blob.encode("utf-8")).hexdigest()
            path = _audit_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            _AUDIT_CACHE["prev"] = record["hash"]
    except Exception:                                   # noqa: BLE001
        pass


def audit_tail(limit: int = 10) -> List[Dict[str, Any]]:
    try:
        with open(_audit_path(), "r", encoding="utf-8") as fh:
            lines = fh.readlines()[-max(1, int(limit)):]
        return [json.loads(l) for l in lines if l.strip()]
    except Exception:                                   # noqa: BLE001
        return []


def audit_verify() -> Dict[str, Any]:
    try:
        with open(_audit_path(), "r", encoding="utf-8") as fh:
            lines = [l for l in fh if l.strip()]
    except Exception:                                   # noqa: BLE001
        return {"ok": True, "entries": 0, "note": "no audit yet"}
    prev = "0" * 64
    for i, line in enumerate(lines):
        rec = json.loads(line)
        stored = rec.pop("hash", "")
        blob = json.dumps(rec, sort_keys=True, ensure_ascii=False)
        if hashlib.sha256(blob.encode("utf-8")).hexdigest() != stored:
            return {"ok": False, "entries": len(lines), "broken_at": i}
        if rec.get("prev") != prev:
            return {"ok": False, "entries": len(lines), "broken_at": i,
                    "reason": "chain"}
        prev = stored
    return {"ok": True, "entries": len(lines)}


# ---------------------------------------------------------------------------
# Embedding store (+ FAISS bridge)
# ---------------------------------------------------------------------------

class EmbeddingStore:
    """JSON vector store with cosine search; optionally FAISS-backed."""

    def __init__(self, path: Optional[str] = None, *, dim: int = 384,
                 model: str = _DEFAULT_MODEL, persist_every: int = 20) -> None:
        self.path = path or str(Path("brain") / "st_embed_store.json")
        self.dim = int(dim)
        self.model = model
        self.persist_every = max(1, int(persist_every))
        self._data: Dict[str, Dict[str, Any]] = {}
        self._dirty = 0
        self._load()

    def _load(self) -> None:
        try:
            raw = json.loads(Path(self.path).read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get("items"), dict):
                self._data = raw["items"]
                self.dim = int(raw.get("dim") or self.dim)
        except Exception:                               # noqa: BLE001
            self._data = {}

    def put(self, key: str, vector: Sequence[float],
            meta: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        vec = unit_norm([float(x) for x in vector[:self.dim]])
        self._data[str(key)] = {"vec": vec, "meta": dict(meta or {})}
        self._dirty += 1
        if self._dirty >= self.persist_every:
            self.flush()
        return {"ok": True, "key": str(key), "dim": len(vec)}

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        item = self._data.get(str(key))
        return None if item is None else {"key": str(key), **item}

    def delete(self, key: str) -> bool:
        self._dirty += 1
        return self._data.pop(str(key), None) is not None

    def keys(self) -> List[str]:
        return sorted(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def search(self, vector: Sequence[float], top_k: int = 5) -> List[Dict[str, Any]]:
        q = unit_norm([float(x) for x in vector[:self.dim]])
        hits = [{"key": key, "score": cosine(q, item["vec"]),
                 "meta": item.get("meta", {})}
                for key, item in self._data.items()]
        hits.sort(key=lambda h: (-h["score"], h["key"]))
        _bump("searches")
        if hits:
            _bump("hits")
        return hits[:max(1, int(top_k))]

    def flush(self) -> str:
        payload = {"version": VERSION, "dim": self.dim, "model": self.model,
                   "items": self._data}
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(str(self.path) + ".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        tmp.replace(Path(self.path))
        self._dirty = 0
        return self.path

    def stats(self) -> Dict[str, Any]:
        return {"keys": len(self._data), "dim": self.dim, "model": self.model,
                "path": self.path, "dirty": self._dirty}

    def to_faiss(self, index_name: str = "st-embed"):
        """Bridge: embeddings ko native FAISS layer mein daal do (ANN search)."""
        from brain.faiss_layer import get_index_store, build_index
        store = get_index_store()
        keys = self.keys()
        vectors = [self._data[k]["vec"] for k in keys]
        idx = build_index(vectors, kind="flat")
        store.put(index_name, idx, meta={"model": self.model, "dim": self.dim,
                                         "keys": keys})
        return {"ok": True, "index": index_name, "n": len(keys)}


# ---------------------------------------------------------------------------
# Tool + router
# ---------------------------------------------------------------------------

def _fmt_hits(hits: Sequence[Dict[str, Any]]) -> str:
    lines = []
    for i, hit in enumerate(hits, 1):
        text = str(hit.get("text") or hit.get("key") or "")[:80]
        lines.append(f"   {i}. {hit['score']:.3f}  {text}")
    return "\n".join(lines) or "   (no hits)"


def tool_st_embed(op: str = "check", model: str = _DEFAULT_MODEL,
                  text: str = "", query: str = "", corpus: str = "",
                  top_k: int = 5, min_score: float = 0.6,
                  truncate_dim: int = 0, limit: int = 20) -> str:
    """Sentence-Transformers layer tool. Returns text; never raises."""
    try:
        action = str(op or "check").strip().lower()
        if action in ("check", "status"):
            view = stats_view()
            return (f"🧬 ST-EMBED LAYER {VERSION} [{LICENSE}]\n"
                    f"   models={view['models']} encoded={view['encoded']} "
                    f"chars={view['chars']} searches={view['searches']}\n"
                    f"   default_model={_DEFAULT_MODEL} dim=384 device=cpu")
        if action == "models":
            lines = [f"🧬 {len(MODEL_CARDS)} model cards:"]
            for name, card in MODEL_CARDS.items():
                lines.append(f"   • {name} dim={card['dim']} "
                             f"max_seq={card['max_seq_length']} — {card['desc']}")
            return "\n".join(lines)
        if action == "encode":
            if not text:
                return "❌ encode needs `text`"
            mdl = SentenceTransformer(model)
            vec = mdl.encode(text, truncate_dim=truncate_dim or None)
            return (f"✅ encoded {len(text)} chars → dim={len(vec)} "
                    f"norm={norm(vec):.4f}\n   head={[round(x, 4) for x in vec[:8]]}")
        if action == "similarity":
            parts = [p.strip() for p in str(text).split("|||")]
            if len(parts) != 2:
                return "❌ similarity needs `a ||| b`"
            mdl = SentenceTransformer(model)
            return f"✅ cosine={mdl.similarity(parts[0], parts[1]):.4f}"
        if action == "search":
            docs = [d.strip() for d in str(corpus).splitlines() if d.strip()]
            if not query or not docs:
                return "❌ search needs `query` and multi-line `corpus`"
            mdl = SentenceTransformer(model, corpus=docs)
            hits = semantic_search(query, docs, mdl, top_k=top_k)
            return f"🔍 top {len(hits)} for: {query[:60]}\n{_fmt_hits(hits)}"
        if action == "mine":
            docs = [d.strip() for d in str(text).split("|||") if d.strip()]
            if len(docs) < 2:
                return "❌ mine needs at least 2 sentences separated by `|||`"
            mdl = SentenceTransformer(model, corpus=docs)
            pairs = paraphrase_mining(mdl, docs, min_score=min_score)
            lines = [f"🧲 {len(pairs)} paraphrase pair(s) ≥ {min_score}"]
            for score, i, j in pairs[:10]:
                lines.append(f"   {score:.3f}  {docs[i][:45]!r} ↔ {docs[j][:45]!r}")
            return "\n".join(lines)
        if action == "eval":
            mdl = SentenceTransformer(model)
            demo_eval = demo()["eval"]
            return ("✅ evaluators: " + json.dumps(demo_eval, ensure_ascii=False))
        if action == "stats":
            return "📊 " + json.dumps(stats_view(), ensure_ascii=False)
        if action == "audit":
            return "📜 " + json.dumps(audit_tail(limit), ensure_ascii=False)[:1500]
        if action == "verify":
            return "🔐 " + json.dumps(audit_verify(), ensure_ascii=False)
        if action == "reset":
            return "♻️ " + json.dumps(reset_stats(), ensure_ascii=False)
        if action == "demo":
            result = demo()
            return ("🧪 demo: " + json.dumps(result["checks"], ensure_ascii=False)
                    + " eval=" + json.dumps(result["eval"], ensure_ascii=False))
        if action == "bench":
            return "🏎️ " + json.dumps(bench(int(top_k) * 100 or 1000),
                                      ensure_ascii=False)
        return (f"❌ unknown op: {op!r} — use check|models|encode|similarity|"
                "search|mine|eval|stats|audit|verify|demo|bench|reset")
    except Exception as exc:                            # noqa: BLE001
        return f"❌ st_embed error: {exc}"


def handle_st_embed_command(text: str, user_input: str = "") -> Optional[str]:
    """Router for `st_embed ...` / `sentence_transformers ...`."""
    raw = str(text or "").strip()
    if not raw:
        return None
    args = raw.split()
    sub = args[0].lower()
    rest = raw[len(args[0]):].strip()
    if sub in ("st_embed", "stembed", "sentence_transformers"):
        if not rest:
            return tool_st_embed("check")
        sub2, _, tail = rest.partition(" ")
        sub2 = sub2.lower()
        _audit("command", sub=sub2)
        if sub2 in ("check", "models", "stats", "audit", "verify", "reset",
                    "demo", "eval"):
            return tool_st_embed(sub2)
        if sub2 == "bench":
            return tool_st_embed("bench", top_k=max(1, int(tail or 10)))
        if sub2 == "encode":
            return tool_st_embed("encode", text=tail)
        if sub2 == "similarity":
            return tool_st_embed("similarity", text=tail)
        if sub2 == "search":
            q, _, corpus = tail.partition("|")
            return tool_st_embed("search", query=q.strip(),
                                 corpus=corpus.replace("|", "\n"))
        if sub2 == "mine":
            return tool_st_embed("mine", text=tail)
        return f"❌ unknown subcommand {sub2!r}"
    return None


def st_embed_get_info() -> Dict[str, Any]:
    return {"name": "st_embed", "version": VERSION, "license": LICENSE,
            "upstream": "UKPLab/sentence-transformers",
            "models": list(MODEL_CARDS),
            "default_model": _DEFAULT_MODEL,
            "tool": "st_embed",
            "routes": ["st_embed", "stembed", "sentence_transformers"]}


# ---------------------------------------------------------------------------
# Demo + bench
# ---------------------------------------------------------------------------

_CORPUS = [
    "Docker image build fails when the base image is missing",
    "Kubernetes pod crash loop due to readiness probe timeout",
    "Postgres query slow because index is missing on the join column",
    "Python asyncio task cancelled when the event loop closes early",
    "React state not updating because the setter mutates the array",
    "Redis cache eviction caused by maxmemory policy allkeys-lru",
    "Git merge conflict resolved with rebase onto main branch",
    "Nginx 502 bad gateway because upstream service is down",
]

_QUERIES = [
    ("docker build broken base image", 0),
    ("k8s restarting pod readiness probe", 1),
    ("postgres slow join no index", 2),
]


def demo() -> Dict[str, Any]:
    corpus = list(_CORPUS)
    model = SentenceTransformer(_DEFAULT_MODEL, corpus=corpus)
    checks: Dict[str, bool] = {}

    vec = model.encode("docker build fails")
    checks["dim_ok"] = len(vec) == model.get_sentence_embedding_dimension()
    checks["normalized"] = abs(norm(vec) - 1.0) < 1e-6
    checks["deterministic"] = model.encode("docker build fails") == vec

    hits = [semantic_search(q, corpus, model, top_k=1)[0]["corpus_id"]
            for q, _ in _QUERIES]
    checks["retrieval_hits"] = hits == [want for _, want in _QUERIES]

    neg = model.similarity("docker build fails", "nginx 502 upstream down")
    pos = model.similarity("docker build fails", corpus[0])
    checks["ranking"] = pos > neg + 0.1
    checks["neg_is_low"] = neg < 0.35

    trunc = model.encode("docker build fails", truncate_dim=64)
    checks["truncate_dim"] = len(trunc) == 64 and abs(norm(trunc) - 1.0) < 1e-6
    checks["truncate_changes"] = trunc != vec[:64]

    char_model = SentenceTransformer("oktimas-char-h128")
    checks["char_model_dim"] = char_model.get_sentence_embedding_dimension() == 128
    typo = char_model.similarity("dockr build fials", "docker build fails")
    other = char_model.similarity("dockr build fials", "nginx upstream")
    checks["typo_robust"] = typo > other

    prompt_vec = model.encode_query("docker build fails")
    checks["prompt_changes_vec"] = prompt_vec != vec

    q_pairs = model.similarity_pairwise(["a b", "c d"], ["a b", "x y"])
    checks["pairwise"] = len(q_pairs) == 2 and q_pairs[0] > q_pairs[1]
    matrix = model.similarity_matrix(["docker", "docker", "nginx"])
    checks["matrix_diag"] = abs(matrix[0][0] - 1.0) < 1e-9 and matrix[0][1] > matrix[0][2]

    store = EmbeddingStore(path=str(Path(tempfile.mkdtemp(prefix="st_demo_")) /
                                    "store.json"), dim=model.dim)
    for i, doc in enumerate(corpus[:4]):
        store.put(f"doc{i}", model.encode(doc), {"text": doc})
    top = store.search(model.encode(corpus[0]), top_k=1)[0]
    checks["store_roundtrip"] = top["key"] == "doc0"
    checks["store_persist"] = Path(store.flush()).exists()
    try:
        Path(store.path).unlink()
    except Exception:                                   # noqa: BLE001
        pass

    triplets = [
        ("docker build fails", corpus[0], corpus[7]),
        ("postgres slow query", corpus[2], corpus[5]),
        ("react state not updating", corpus[4], corpus[3]),
    ]
    adapter = TripletAdapter(model, lr=0.1, margin=0.2, epochs=8)
    fit = adapter.fit(triplets)
    checks["adapter_not_worse"] = fit["after"] >= fit["before"]

    sample_pairs = [(corpus[0], "docker image build error", 5.0),
                    (corpus[1], "kubernetes pod restarting", 4.0),
                    (corpus[2], "postgres index missing slow", 4.5),
                    (corpus[0], "redis eviction policy", 0.5),
                    (corpus[3], "nginx bad gateway", 1.0)]
    eval_out = {
        "similarity": EmbeddingSimilarityEvaluator(model, sample_pairs)(),
        "triplet": TripletEvaluator(model, triplets)(),
        "binary": BinaryClassificationEvaluator(
            model, [(a, b, 1 if g >= 3 else 0) for a, b, g in sample_pairs])(),
    }
    checks["spearman_positive"] = eval_out["similarity"]["spearman"] > 0.3
    checks["triplet_acc"] = eval_out["triplet"]["accuracy"] >= 0.66

    _bump("runs")
    _persist_stats(force=True)
    _audit("demo", model=_DEFAULT_MODEL, checks=len(checks))
    return {"model": _DEFAULT_MODEL, "dim": model.dim,
            "checks": checks, "eval": eval_out, "adapter": fit}


def bench(n: int = 1000) -> Dict[str, Any]:
    n = max(10, int(n))
    corpus = [f"{_CORPUS[i % len(_CORPUS)]} variant {i}" for i in range(n)]
    out: Dict[str, Any] = {"docs": n}
    for name in ("oktimas-char-h128", "oktimas-mini-l6-h256",
                 "oktimas-base-l12-h384"):
        model = SentenceTransformer(name, corpus=corpus[:200])
        t0 = time.perf_counter()
        vectors = model.encode(corpus)
        enc_ms = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter()
        hits = semantic_search(_QUERIES[0][0], corpus, model, top_k=5,
                               corpus_embeddings=vectors)
        search_ms = (time.perf_counter() - t0) * 1000.0
        out[name] = {"dim": model.dim,
                     "encode_ms": round(enc_ms, 1),
                     "per_doc_ms": round(enc_ms / n, 3),
                     "docs_per_s": int(n / max(enc_ms, 1e-6) * 1000),
                     "search5_ms": round(search_ms, 1),
                     "top1": hits[0]["corpus_id"] if hits else None,
                     "vecs": len(vectors)}
    return out
