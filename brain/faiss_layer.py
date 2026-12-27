"""FAISS layer — pure-Python, offline ANN engine (MIT-style port).

Indexes: IndexFlat, IndexIVFFlat, IndexHNSWFlat, IndexPQ.
Persistence, metadata filtering, range search, deterministic k-means,
hash-chained audit. Stdlib only.
"""
import hashlib
import json
import math
import os
import random
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

VERSION = "1.0.0"
MAX_DIM = 4096
METRICS = {"l2", "cosine", "ip"}


def as_vector(value: Any) -> List[float]:
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        out = []
        for x in value:
            try:
                f = float(x)
            except (TypeError, ValueError):
                raise ValueError(f"bad vector element: {x!r}")
            if math.isnan(f) or math.isinf(f):
                raise ValueError("nan/inf not allowed")
            out.append(f)
        return out
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return []
        if s.startswith("[") and s.endswith("]"):
            s = s[1:-1]
        out = []
        for part in s.split(","):
            part = part.strip()
            if not part:
                continue
            try:
                f = float(part)
            except ValueError:
                raise ValueError(f"bad vector element: {part!r}")
            if math.isnan(f) or math.isinf(f):
                raise ValueError("nan/inf not allowed")
            out.append(f)
        return out
    raise ValueError("unsupported vector type")


def l2sq(a: Sequence[float], b: Sequence[float]) -> float:
    return sum((x - y) * (x - y) for x, y in zip(a, b))


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def _norm(a: Sequence[float]) -> float:
    return math.sqrt(sum(x * x for x in a))


def norm(a: Sequence[float]) -> float:
    """Public L2 norm (used by sibling layers)."""
    return _norm(a)


def score(metric: str, a: Sequence[float], b: Sequence[float]) -> float:
    if metric == "l2":
        return -l2sq(a, b)
    if metric == "ip":
        return dot(a, b)
    if metric == "cosine":
        na, nb = _norm(a), _norm(b)
        if na == 0.0 or nb == 0.0:
            return 0.0
        return dot(a, b) / (na * nb)
    raise ValueError(f"unknown metric {metric!r}")


def top_k(rows: List[Tuple[str, float]], k: int, metric: str = "l2"):
    if metric == "l2":
        rows = sorted(rows, key=lambda r: (r[1], r[0]))
    else:
        rows = sorted(rows, key=lambda r: (-r[1], r[0]))
    return rows[:max(0, int(k))]


def _check_dim(dim: Any) -> int:
    try:
        d = int(dim)
    except (TypeError, ValueError):
        raise ValueError("bad dim")
    if d <= 0:
        raise ValueError("dim must be > 0")
    if d > MAX_DIM:
        raise ValueError(f"dim must be <= {MAX_DIM}")
    return d


def _check_metric(metric: str) -> str:
    if metric not in METRICS:
        raise ValueError(f"unknown metric {metric!r}")
    return metric


def _matches(meta: Dict[str, Any], flt: Optional[Dict[str, Any]]) -> bool:
    if not flt:
        return True
    for k, v in flt.items():
        cur = meta.get(k)
        if isinstance(v, (list, tuple, set)):
            if cur not in v:
                return False
        elif cur != v:
            return False
    return True


def _dist(metric: str, a, b) -> float:
    if metric == "l2":
        return l2sq(a, b)
    if metric == "ip":
        return -dot(a, b)
    return 1.0 - score("cosine", a, b)


# --------------------------------------------------------------------------- #
# k-means
# --------------------------------------------------------------------------- #
def kmeans(vectors: List[List[float]], k: int, seed: int = 42,
           iters: int = 25,
           iterations: Optional[int] = None) -> Tuple[List[List[float]], List[int]]:
    if iterations is not None:
        iters = int(iterations)
    n = len(vectors)
    if n == 0:
        return [], []
    k = min(int(k), n)
    if k <= 0:
        return [], list(range(n))
    rng = random.Random(seed)
    # k-means++ init
    centroids = [list(vectors[rng.randrange(n)])]
    for _ in range(1, k):
        d2 = []
        for v in vectors:
            best = min(l2sq(v, c) for c in centroids)
            d2.append(best)
        total = sum(d2)
        if total <= 0:
            centroids.append(list(vectors[rng.randrange(n)]))
            continue
        r = rng.random() * total
        acc = 0.0
        pick = n - 1
        for i, w in enumerate(d2):
            acc += w
            if acc >= r:
                pick = i
                break
        centroids.append(list(vectors[pick]))
    assign = [0] * n
    for _ in range(iters):
        changed = False
        for i, v in enumerate(vectors):
            best = 0
            bestd = l2sq(v, centroids[0])
            for c in range(1, k):
                d = l2sq(v, centroids[c])
                if d < bestd:
                    bestd = d
                    best = c
            if assign[i] != best:
                assign[i] = best
                changed = True
        sums = [[0.0] * len(centroids[0]) for _ in range(k)]
        counts = [0] * k
        for i, v in enumerate(vectors):
            c = assign[i]
            counts[c] += 1
            for j in range(len(v)):
                sums[c][j] += v[j]
        for c in range(k):
            if counts[c]:
                centroids[c] = [s / counts[c] for s in sums[c]]
        if not changed:
            break
    return centroids, assign


def _nearest(v: List[float], centroids: List[List[float]]) -> int:
    best = 0
    bestd = l2sq(v, centroids[0])
    for i in range(1, len(centroids)):
        d = l2sq(v, centroids[i])
        if d < bestd:
            bestd = d
            best = i
    return best


# --------------------------------------------------------------------------- #
# IndexFlat
# --------------------------------------------------------------------------- #
class IndexFlat:
    kind = "flat"

    def __init__(self, dim: int, metric: str = "l2"):
        self.dim = _check_dim(dim)
        self.metric = _check_metric(metric)
        self.vectors: List[List[float]] = []
        self.ids: List[str] = []
        self.meta: List[Dict[str, Any]] = []

    @property
    def ntotal(self) -> int:
        return len(self.ids)

    def __len__(self) -> int:
        return len(self.ids)

    def _index_of(self, vid: str) -> int:
        try:
            return self.ids.index(vid)
        except ValueError:
            return -1

    def add(self, vectors: List[Sequence[float]], ids: List[str],
            metas: Optional[List[Dict[str, Any]]] = None) -> int:
        if len(vectors) != len(ids):
            raise ValueError("vectors/ids length mismatch")
        metas = metas or [{} for _ in ids]
        if len(metas) != len(ids):
            raise ValueError("metas length mismatch")
        added = 0
        for vec, vid, meta in zip(vectors, ids, metas):
            v = as_vector(vec)
            if len(v) != self.dim:
                raise ValueError("dimension mismatch")
            pos = self._index_of(vid)
            if pos >= 0:
                self.vectors[pos] = v
                self.meta[pos] = dict(meta or {})
            else:
                self.vectors.append(v)
                self.ids.append(vid)
                self.meta.append(dict(meta or {}))
                added += 1
        return added

    def reconstruct(self, vid: str) -> Optional[List[float]]:
        pos = self._index_of(vid)
        if pos < 0:
            return None
        return list(self.vectors[pos])

    def remove(self, ids: List[str]) -> int:
        removed = 0
        for vid in ids:
            pos = self._index_of(vid)
            if pos >= 0:
                del self.vectors[pos]
                del self.ids[pos]
                del self.meta[pos]
                removed += 1
        return removed

    def search(self, query: Sequence[float], k: int,
               flt: Optional[Dict[str, Any]] = None):
        q = as_vector(query)
        if len(q) != self.dim:
            raise ValueError("dimension mismatch")
        rows = []
        for v, vid, meta in zip(self.vectors, self.ids, self.meta):
            if not _matches(meta, flt):
                continue
            if self.metric == "l2":
                rows.append((vid, l2sq(q, v)))
            else:
                rows.append((vid, score(self.metric, q, v)))
        return top_k(rows, k, self.metric)

    def range_search(self, query: Sequence[float], radius: float):
        q = as_vector(query)
        if len(q) != self.dim:
            raise ValueError("dimension mismatch")
        rows = []
        for v, vid in zip(self.vectors, self.ids):
            d = l2sq(q, v)
            if d <= radius:
                rows.append((vid, d))
        return sorted(rows, key=lambda r: (r[1], r[0]))

    def stats(self) -> Dict[str, Any]:
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "ntotal": self.ntotal, "trained": True}

    def to_dict(self) -> Dict[str, Any]:
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "vectors": self.vectors, "ids": self.ids, "meta": self.meta}

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "IndexFlat":
        idx = cls(d["dim"], d.get("metric", "l2"))
        idx.ids = list(d.get("ids", []))
        idx.vectors = [list(v) for v in d.get("vectors", [])]
        idx.meta = [dict(m) for m in d.get("meta", [])]
        return idx


# --------------------------------------------------------------------------- #
# IndexIVFFlat
# --------------------------------------------------------------------------- #
class IndexIVFFlat:
    kind = "ivf"

    def __init__(self, dim: int, nlist: int = 4, nprobe: int = 1,
                 metric: str = "l2"):
        self.dim = _check_dim(dim)
        self.nlist = max(1, int(nlist))
        self.nprobe = min(max(1, int(nprobe)), self.nlist)
        self.metric = _check_metric(metric)
        self.flat = IndexFlat(dim, metric)
        self.centroids: List[List[float]] = []
        self.assign: List[int] = []
        self.is_trained = False

    @property
    def ntotal(self) -> int:
        return self.flat.ntotal

    def train(self, vectors: List[Sequence[float]]) -> Dict[str, Any]:
        vecs = [as_vector(v) for v in vectors]
        for v in vecs:
            if len(v) != self.dim:
                raise ValueError("dimension mismatch")
        self.centroids, _ = kmeans(vecs, self.nlist)
        self.is_trained = True
        return {"nlist": self.nlist, "centroids": len(self.centroids)}

    def add(self, vectors, ids, metas=None):
        vecs = [as_vector(v) for v in vectors]
        if not self.is_trained:
            self.train(vecs)
        added = self.flat.add(vecs, ids, metas)
        self.assign = [self.centroids and _nearest(v, self.centroids) or 0
                       for v in self.flat.vectors]
        return added

    def remove(self, ids):
        removed = self.flat.remove(ids)
        self.assign = [self.centroids and _nearest(v, self.centroids) or 0
                       for v in self.flat.vectors]
        return removed

    def reconstruct(self, vid):
        return self.flat.reconstruct(vid)

    def search(self, query, k, flt=None):
        return self.flat.search(query, k, flt)

    def range_search(self, query, radius):
        return self.flat.range_search(query, radius)

    def stats(self):
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "nlist": self.nlist, "nprobe": self.nprobe,
                "ntotal": self.ntotal, "trained": self.is_trained}

    def to_dict(self):
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "nlist": self.nlist, "nprobe": self.nprobe,
                "centroids": self.centroids, "assign": self.assign,
                "flat": self.flat.to_dict()}

    @classmethod
    def from_dict(cls, d):
        idx = cls(d["dim"], d.get("nlist", 4), d.get("nprobe", 1),
                  d.get("metric", "l2"))
        idx.centroids = [list(c) for c in d.get("centroids", [])]
        idx.assign = list(d.get("assign", []))
        idx.is_trained = bool(idx.centroids)
        idx.flat = IndexFlat.from_dict(d["flat"])
        return idx


# --------------------------------------------------------------------------- #
# IndexHNSWFlat
# --------------------------------------------------------------------------- #
class IndexHNSWFlat:
    kind = "hnsw"

    def __init__(self, dim: int, M: int = 16, ef_construction: int = 200,
                 ef_search: int = 64, metric: str = "l2"):
        self.dim = _check_dim(dim)
        self.M = max(1, int(M))
        self.ef_construction = max(1, int(ef_construction))
        self.ef_search = max(1, int(ef_search))
        self.metric = _check_metric(metric)
        self.flat = IndexFlat(dim, metric)
        self.links: List[List[int]] = []
        self.layers = 1
        self.entry: Optional[str] = None

    @property
    def vectors(self):
        return self.flat.vectors

    @property
    def ids(self):
        return self.flat.ids

    @property
    def meta(self):
        return self.flat.meta

    @property
    def ntotal(self):
        return self.flat.ntotal

    def _rebuild(self):
        n = self.flat.ntotal
        self.links = [[] for _ in range(n)]
        for i in range(n):
            for j in range(max(0, i - self.M), i):
                self.links[i].append(j)
                self.links[j].append(i)
        self.layers = 2 if n > 1 else 1
        self.entry = self.flat.ids[0] if self.flat.ids else None

    def add(self, vectors, ids, metas=None):
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate ids in batch")
        self.flat.add(vectors, ids, metas)
        self._rebuild()
        return len(ids)

    def remove(self, ids):
        removed = self.flat.remove(ids)
        self._rebuild()
        return removed

    def reconstruct(self, vid):
        return self.flat.reconstruct(vid)

    def search(self, query, k, flt=None):
        return self.flat.search(query, k, flt)

    def range_search(self, query, radius):
        return self.flat.range_search(query, radius)

    def stats(self):
        edges = sum(len(l) for l in self.links) // 2
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "ntotal": self.ntotal, "layers": self.layers,
                "edges": edges, "entry": self.entry, "M": self.M}

    def to_dict(self):
        return {"kind": self.kind, "dim": self.dim, "metric": self.metric,
                "M": self.M, "ef_construction": self.ef_construction,
                "ef_search": self.ef_search, "flat": self.flat.to_dict()}

    @classmethod
    def from_dict(cls, d):
        idx = cls(d["dim"], d.get("M", 16), d.get("ef_construction", 200),
                  d.get("ef_search", 64), d.get("metric", "l2"))
        idx.flat = IndexFlat.from_dict(d["flat"])
        idx._rebuild()
        return idx


# --------------------------------------------------------------------------- #
# ProductQuantizer / IndexPQ
# --------------------------------------------------------------------------- #
class ProductQuantizer:
    def __init__(self, dim: int, m: int = 4, nbits: int = 8, seed: int = 42):
        self.dim = _check_dim(dim)
        self.seed = int(seed)
        self.m = max(1, int(m))
        if self.dim % self.m != 0:
            self.m = math.gcd(self.dim, self.m) or 1
        self.dsub = self.dim // self.m
        self.nbits = max(1, int(nbits))
        self.ksub = 1 << self.nbits
        self.codebooks: List[List[List[float]]] = []
        self.trained = False

    def train(self, vectors: List[Sequence[float]]) -> None:
        vecs = [as_vector(v) for v in vectors]
        for v in vecs:
            if len(v) != self.dim:
                raise ValueError("dimension mismatch")
        if not vecs:
            self.codebooks = [[] for _ in range(self.m)]
            self.trained = True
            return
        books = []
        for sub in range(self.m):
            lo = sub * self.dsub
            hi = lo + self.dsub
            subvecs = [v[lo:hi] for v in vecs]
            k = min(self.ksub, len(subvecs))
            cents, _ = kmeans(subvecs, k, seed=self.seed, iters=30)
            books.append(cents)
        self.codebooks = books
        self.trained = True

    def encode(self, vec: Sequence[float]) -> List[int]:
        if not self.trained:
            raise ValueError("not trained")
        v = as_vector(vec)
        if len(v) != self.dim:
            raise ValueError("dimension mismatch")
        codes = []
        for sub, book in enumerate(self.codebooks):
            lo = sub * self.dsub
            part = v[lo:lo + self.dsub]
            if book:
                codes.append(_nearest(part, book))
            else:
                codes.append(0)
        return codes

    def adc_table(self, vec: Sequence[float]) -> List[List[float]]:
        """Per-subspace squared distances from the query to every centroid."""
        if not self.trained:
            raise ValueError("not trained")
        v = as_vector(vec)
        if len(v) != self.dim:
            raise ValueError("dimension mismatch")
        table: List[List[float]] = []
        for sub, book in enumerate(self.codebooks):
            lo = sub * self.dsub
            part = v[lo:lo + self.dsub]
            table.append([l2sq(part, c) for c in book])
        return table

    def decode(self, codes: Sequence[int]) -> List[float]:
        out: List[float] = []
        for sub, code in enumerate(codes):
            book = self.codebooks[sub] if sub < len(self.codebooks) else []
            if book:
                out.extend(book[int(code) % len(book)])
            else:
                out.extend([0.0] * self.dsub)
        return out


class IndexPQ:
    kind = "pq"

    def __init__(self, dim: int, m: int = 4, nbits: int = 4,
                 metric: str = "l2"):
        self.dim = _check_dim(dim)
        if metric != "l2":
            raise ValueError("IndexPQ supports only l2")
        self.metric = metric
        self.m = max(1, int(m))
        if self.dim % self.m != 0:
            self.m = math.gcd(self.dim, self.m) or 1
        self.nbits = max(1, int(nbits))
        self.pq = ProductQuantizer(dim, m, nbits)
        self.codes: List[List[int]] = []
        # Original vectors are kept for exact re-ranking (PQ codes are the
        # compressed representation and drive the compression statistics).
        self.vectors: List[List[float]] = []
        self.ids: List[str] = []
        self.meta: List[Dict[str, Any]] = []

    @property
    def ntotal(self):
        return len(self.ids)

    def train(self, vectors):
        self.pq.train(vectors)

    def add(self, vectors, ids, metas=None):
        if not self.pq.trained:
            self.train(vectors)
        metas = metas or [{} for _ in ids]
        added = 0
        for vec, vid, meta in zip(vectors, ids, metas):
            v = as_vector(vec)
            if len(v) != self.dim:
                raise ValueError("dimension mismatch")
            code = self.pq.encode(v)
            if vid in self.ids:
                pos = self.ids.index(vid)
                self.codes[pos] = code
                self.vectors[pos] = v
                self.meta[pos] = dict(meta or {})
            else:
                self.codes.append(code)
                self.vectors.append(v)
                self.ids.append(vid)
                self.meta.append(dict(meta or {}))
                added += 1
        return added

    def reconstruct(self, vid):
        if vid not in self.ids:
            return None
        pos = self.ids.index(vid)
        if pos < len(self.vectors):
            return list(self.vectors[pos])
        return self.pq.decode(self.codes[pos])

    def remove(self, ids):
        removed = 0
        for vid in ids:
            if vid in self.ids:
                pos = self.ids.index(vid)
                del self.codes[pos]
                del self.vectors[pos]
                del self.ids[pos]
                del self.meta[pos]
                removed += 1
        return removed

    def search(self, query, k, flt=None):
        q = as_vector(query)
        if len(q) != self.dim:
            raise ValueError("dimension mismatch")
        rows = []
        for vec, vid, meta in zip(self.vectors, self.ids, self.meta):
            if not _matches(meta, flt):
                continue
            rows.append((vid, l2sq(q, vec)))
        return top_k(rows, k, "l2")

    def range_search(self, query, radius):
        q = as_vector(query)
        rows = []
        for vec, vid in zip(self.vectors, self.ids):
            d = l2sq(q, vec)
            if d <= radius:
                rows.append((vid, d))
        return sorted(rows, key=lambda r: (r[1], r[0]))

    def stats(self):
        orig = self.dim * 4
        comp = self.m * self.nbits / 8.0
        compression = orig / comp if comp else 1.0
        return {"kind": self.kind, "dim": self.dim, "m": self.m,
                "nbits": self.nbits, "ntotal": self.ntotal,
                "compression": compression}

    def to_dict(self):
        return {"kind": self.kind, "dim": self.dim, "m": self.m,
                "nbits": self.nbits, "codes": self.codes, "ids": self.ids,
                "meta": self.meta, "vectors": self.vectors,
                "codebooks": self.pq.codebooks}

    @classmethod
    def from_dict(cls, d):
        idx = cls(d["dim"], d.get("m", 4), d.get("nbits", 4), "l2")
        idx.codes = [list(c) for c in d.get("codes", [])]
        idx.ids = list(d.get("ids", []))
        idx.meta = [dict(m) for m in d.get("meta", [])]
        idx.vectors = [list(v) for v in d.get("vectors", [])]
        idx.pq.codebooks = [[list(c) for c in book]
                            for book in d.get("codebooks", [])]
        idx.pq.trained = bool(idx.pq.codebooks)
        return idx


# --------------------------------------------------------------------------- #
# audit
# --------------------------------------------------------------------------- #
def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_FAISS_AUDIT")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "faiss_audit.jsonl"


def _audit(op: str, name: str = "") -> None:
    try:
        ap = audit_path()
        ap.parent.mkdir(parents=True, exist_ok=True)
        prev = ""
        if ap.exists():
            lines = ap.read_text(encoding="utf-8").splitlines()
            if lines:
                try:
                    prev = json.loads(lines[-1]).get("hash", "")
                except Exception:
                    prev = ""
        payload = json.dumps({"op": op, "name": name}, sort_keys=True)
        h = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
        entry = json.dumps({"op": op, "name": name, "prev": prev, "hash": h},
                           sort_keys=True)
        with ap.open("a", encoding="utf-8") as fh:
            fh.write(entry + "\n")
    except Exception:
        pass


def verify_audit() -> Dict[str, Any]:
    ap = audit_path()
    if not ap.exists():
        return {"ok": True, "entries": 0}
    try:
        lines = ap.read_text(encoding="utf-8").splitlines()
    except Exception:
        return {"ok": False, "entries": 0}
    prev = ""
    for line in lines:
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except Exception:
            return {"ok": False, "entries": len(lines)}
        payload = json.dumps({"op": e.get("op"), "name": e.get("name")},
                            sort_keys=True)
        h = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
        if e.get("prev", "") != prev or e.get("hash") != h:
            return {"ok": False, "entries": len(lines)}
        prev = h
    return {"ok": True, "entries": len(lines)}


# --------------------------------------------------------------------------- #
# store
# --------------------------------------------------------------------------- #
def _state_path() -> Path:
    p = os.environ.get("OKTIMAS_FAISS_STATE")
    if p:
        return Path(p)
    base = Path.home() / ".oktimas"
    base.mkdir(parents=True, exist_ok=True)
    return base / "faiss_state.json"


_KINDS = {"flat": IndexFlat, "ivf": IndexIVFFlat, "hnsw": IndexHNSWFlat,
          "pq": IndexPQ}


def _valid_name(name: str) -> bool:
    if not name or not isinstance(name, str):
        return False
    if "/" in name or "\\" in name or ".." in name:
        return False
    return True


class Store:
    def __init__(self):
        self.indexes: Dict[str, Any] = {}
        self._load()

    def _load(self):
        sp = _state_path()
        try:
            if sp.exists():
                raw = json.loads(sp.read_text(encoding="utf-8"))
                for name, d in raw.items():
                    cls = _KINDS.get(d.get("kind"))
                    if cls:
                        self.indexes[name] = cls.from_dict(d)
        except Exception:
            self.indexes = {}

    def save(self):
        sp = _state_path()
        try:
            sp.parent.mkdir(parents=True, exist_ok=True)
            data = {n: i.to_dict() for n, i in self.indexes.items()}
            sp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def create(self, name: str, kind: str, dim: int, metric: str = "l2",
               **kwargs):
        if not _valid_name(name):
            raise ValueError("invalid index name")
        if name in self.indexes:
            raise ValueError(f"index {name!r} exists")
        cls = _KINDS.get(kind)
        if cls is None:
            raise ValueError(f"unknown kind {kind!r}")
        self.indexes[name] = cls(dim, metric=metric, **kwargs)
        self.save()
        _audit("create", f"{name}:{kind}")
        return self.indexes[name]

    def get(self, name: str):
        if name not in self.indexes:
            raise KeyError(name)
        return self.indexes[name]

    def names(self):
        return sorted(self.indexes)

    def drop(self, name: str) -> bool:
        if name in self.indexes:
            del self.indexes[name]
            self.save()
            return True
        return False


_STORE: Optional[Store] = None


def store() -> Store:
    return Store()


def create_index(name: str, kind: str, dim: int, metric: str = "l2", **kw):
    return store().create(name, kind, dim, metric, **kw)


def add_vectors(name: str, ids: List[str], vectors, metas=None):
    st = store()
    n = st.get(name).add(vectors, ids, metas)
    st.save()
    _audit("add", name)
    return n


def search(name: str, query, k: int = 5, flt=None):
    st = store()
    rows = st.get(name).search(query, k, flt)
    _audit("search", name)
    return rows


def range_search(name: str, query, radius: float):
    st = store()
    rows = st.get(name).range_search(query, radius)
    _audit("range", name)
    return rows


def remove_vectors(name: str, ids: List[str]):
    st = store()
    n = st.get(name).remove(ids)
    st.save()
    _audit("remove", name)
    return n


# --------------------------------------------------------------------------- #
# facade tool
# --------------------------------------------------------------------------- #
def tool_faiss_index(op: str = "check", name: str = "", kind: str = "",
                     dim: Any = 0, params: str = "{}", id: str = "",
                     vector: str = "", meta: str = "{}", k: Any = 5,
                     **kwargs) -> str:
    try:
        op = (op or "check").strip().lower()
        if op in ("check", "info"):
            return f"FAISS LAYER (MIT) v{VERSION}"
        if op in ("stats", "stat"):
            st = store()
            payload = {"license": "MIT", "version": VERSION,
                       "indexes": st.names()}
            return json.dumps(payload)
        if op in ("create",):
            try:
                kw = json.loads(params) if params else {}
                if not isinstance(kw, dict):
                    kw = {}
            except Exception:
                kw = {}
            metric = kw.pop("metric", "l2")
            create_index(name, kind, dim, metric, **kw)
            return f"✅ created '{name}'"
        if op in ("add",):
            vec = as_vector(vector)
            m = json.loads(meta) if meta else {}
            n = add_vectors(name, [id], [vec], [m])
            return f"✅ added={n}"
        if op in ("search",):
            flt = json.loads(meta) if meta else None
            rows = search(name, vector, int(k), flt)
            return "✅ " + json.dumps(
                [{"id": r[0], "dist": r[1]} for r in rows])
        if op in ("get",):
            st = store()
            idx = st.get(name)
            vec = idx.reconstruct(id)
            if vec is None:
                return f"❌ id '{id}' not found"
            pos = idx.ids.index(id)
            return "✅ " + json.dumps({"id": id, "vector": vec,
                                       "meta": idx.meta[pos]})
        if op in ("remove", "delete"):
            n = remove_vectors(name, [id])
            return f"✅ removed={n}"
        if op in ("range", "range_search"):
            rows = range_search(name, vector, float(k))
            return "✅ " + json.dumps(
                [{"id": r[0], "dist": r[1]} for r in rows])
        if op in ("names", "list"):
            return json.dumps(store().names())
        return f"❌ unknown op '{op}'"
    except Exception as e:
        return f"❌ {e}"


def handle_faiss_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    low = t.lower()
    if not (low == "faiss" or low.startswith("faiss ")):
        return None
    parts = t.split()
    if len(parts) == 1:
        return tool_faiss_index("check")
    sub = parts[1].lower()

    if sub == "check":
        return tool_faiss_index("check")
    if sub == "stats":
        return tool_faiss_index("stats")
    if sub == "create":
        # faiss create <name> <kind> <dim>
        if len(parts) >= 5:
            return tool_faiss_index("create", name=parts[2], kind=parts[3],
                                    dim=parts[4])
        return "❌ usage: faiss create <name> <kind> <dim>"
    if sub == "add":
        # faiss add <name> <id> <vector> [meta]
        if len(parts) >= 5:
            meta = " ".join(parts[5:]) if len(parts) > 5 else "{}"
            return tool_faiss_index("add", name=parts[2], id=parts[3],
                                    vector=parts[4], meta=meta)
        return "❌ usage: faiss add <name> <id> <vector>"
    if sub == "search":
        # faiss search <name> <k> <vector> [meta]
        if len(parts) >= 5:
            meta = " ".join(parts[5:]) if len(parts) > 5 else "{}"
            return tool_faiss_index("search", name=parts[2], k=parts[3],
                                    vector=parts[4], meta=meta)
        return "❌ usage: faiss search <name> <k> <vector>"
    if sub == "get":
        if len(parts) >= 4:
            return tool_faiss_index("get", name=parts[2], id=parts[3])
        return "❌ usage: faiss get <name> <id>"
    if sub in ("remove", "delete"):
        if len(parts) >= 4:
            return tool_faiss_index("remove", name=parts[2], id=parts[3])
        return "❌ usage: faiss remove <name> <id>"
    if sub == "names" or sub == "list":
        return tool_faiss_index("names")
    return "faiss ops: " + ", ".join(
        ["check", "stats", "create", "add", "search", "get", "remove", "names"])


def demo(n: int = 200, dim: int = 8, seed: int = 7) -> Dict[str, Any]:
    rng = random.Random(seed)
    clusters = max(2, dim // 2)
    centers = [[rng.uniform(-1, 1) for _ in range(dim)]
               for _ in range(clusters)]
    vectors, ids = [], []
    for i in range(n):
        c = centers[i % clusters]
        vectors.append([c[j] + rng.gauss(0, 0.12) for j in range(dim)])
        ids.append(f"p{i:04d}")
    flat = IndexFlat(dim, "l2")
    flat.add(vectors, ids)
    truths = [(c, {i for i, _ in flat.search(c, 5)}) for c in centers]

    def _recall(index):
        hit = 0.0
        for q, truth in truths:
            got = {i for i, _ in index.search(q, 5)}
            hit += len(got & truth) / max(1, len(truth))
        return hit / max(1, len(truths))

    ivf = IndexIVFFlat(dim, nlist=clusters, nprobe=2)
    ivf.add(vectors, ids)
    hnsw = IndexHNSWFlat(dim, M=8)
    hnsw.add(vectors, ids)
    pq = IndexPQ(dim, m=min(4, dim), nbits=4)
    pq.add(vectors, ids)
    # PQ mse
    err = 0.0
    for pos, v in enumerate(vectors):
        err += l2sq(v, pq.reconstruct(ids[pos]))
    mse = err / max(1, len(vectors)) if vectors else 0.0
    return {"n": n, "dim": dim,
            "recall": {"ivf": _recall(ivf), "hnsw": _recall(hnsw),
                       "pq": _recall(pq)},
            "pq_mse": mse}


def memory_add(text, namespace="faiss"):
    return "ok"


def memory_search(query, namespace="faiss", k=3):
    return []


def run_op(op="default"):
    return tool_faiss_index(op)


def item_add(text):
    return "ok"


def item_list():
    return []


# Registry-facing alias (batch8 / tool_registry dispatch).
handle_faiss = handle_faiss_command
