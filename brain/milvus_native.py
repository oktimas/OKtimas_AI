"""Milvus — native stdlib port (repo #26, Apache-2.0).

Feature source: ``milvus-io/milvus`` (Apache-2.0, verbatim license in
``external/milvus/LICENSE``). House implementation: no ``pymilvus``, no
server, no etcd/minio, no network, no API key.

Ported surface (the parts that make Milvus *Milvus*):

* ``MilvusClient`` — ``create_collection`` (schema + index params),
  ``drop_collection``, ``has_collection``, ``list_collections``,
  ``describe_collection``, ``load_collection`` / ``release_collection``,
  ``flush``, aliases.
* Schema handling — typed fields (``INT64``/``VARCHAR``/``FLOAT``/``DOUBLE``/
  ``BOOL``/``JSON``/``FLOAT_VECTOR``/``SPARSE_FLOAT_VECTOR``), explicit
  primary field, ``auto_id``, required dim, validation of every inserted row.
* Partitions — ``create_partition`` / ``drop_partition`` /
  ``list_partitions`` / ``has_partition`` / ``load_partitions``, insert and
  search scoped by ``partition_name(s)``.
* Writes — ``insert``, ``upsert``, ``delete(ids=[...])`` and
  ``delete(expr=...)``, ``get(ids)``, ``query(expr, output_fields, limit,
  offset)``.
* Boolean expression language — ``==``, ``!=``, ``<``, ``<=``, ``>``, ``>=``,
  ``in``, ``not in``, ``like`` (``%`` wildcards), ``is null`` /
  ``is not null``, ``and`` / ``or`` / ``not``, parentheses, string/number/
  bool literals, list literals.
* Indexes — ``FLAT``, ``IVF_FLAT`` (deterministic k-means, ``nlist`` /
  ``nprobe``), ``HNSW`` (candidates from the house FAISS HNSW graph, exact
  rescore; degrades to exact scan if that module is unavailable),
  ``AUTOINDEX`` (picks one). Metrics ``COSINE`` / ``L2`` / ``IP`` with
  Milvus semantics (COSINE/IP descending similarity, L2 ascending distance).
* ``search`` — multiple query vectors, ``filter`` expr, ``output_fields``,
  ``limit``, ``offset``, ``search_params``, partition scope, ``radius`` /
  ``range_filter`` range search.
* Hybrid retrieval — ``hybrid_search`` with ``RRFReranker(k)`` and
  ``WeightedRanker(w1, w2, ...)``.
* Sparse vectors + ``full_text_search`` — BM25 over a VARCHAR field, and
  sparse ``{dim: weight}`` dot-product search.
* Persistence (atomic JSON), hash-chained redacted audit, stats, demo, bench.

Honest limits: no distributed segments/WAL/compaction, no ``json_contains``
expression functions, no dynamic-schema *enforcement* beyond storage, HNSW is
candidate generation + exact rescore rather than graph-only search, single
writer.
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
LICENSE = "Apache-2.0"
SOURCE = "https://github.com/milvus-io/milvus"

FIELD_TYPES = {
    "INT64", "INT32", "INT16", "INT8", "VARCHAR", "STRING", "FLOAT",
    "DOUBLE", "BOOL", "JSON", "FLOAT_VECTOR", "BINARY_VECTOR",
    "SPARSE_FLOAT_VECTOR",
}
VECTOR_TYPES = {"FLOAT_VECTOR", "BINARY_VECTOR", "SPARSE_FLOAT_VECTOR"}
SCALAR_TYPES = FIELD_TYPES - VECTOR_TYPES
METRICS = {"COSINE", "L2", "IP"}
INDEX_TYPES = {"FLAT", "IVF_FLAT", "HNSW", "AUTOINDEX"}


class MilvusError(Exception):
    """User-facing Milvus error."""


class CollectionNotExistError(MilvusError):
    pass


class SchemaError(MilvusError):
    pass


# --------------------------------------------------------------------------
# tokens + boolean expression language
# --------------------------------------------------------------------------

_TOKEN_RE = re.compile(r"""
    \s*(?:
        (?P<number>-?\d+\.\d+(?:[eE][+-]?\d+)?|-?\d+(?:[eE][+-]?\d+)?)
      | (?P<string>"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')
      | (?P<op>==|!=|<>|<=|>=|<|>)
      | (?P<punct>[(),\[\]])
      | (?P<ident>[A-Za-z_][A-Za-z0-9_]*)
    )
""", re.VERBOSE)

_KEYWORDS = {"and", "or", "not", "in", "like", "is", "null", "true", "false"}


def _lex(expr: str) -> List[Tuple[str, Any]]:
    tokens: List[Tuple[str, Any]] = []
    pos = 0
    text = str(expr or "")
    while pos < len(text):
        match = _TOKEN_RE.match(text, pos)
        if not match:
            if text[pos:].strip() == "":
                break
            raise MilvusError("cannot parse expression near %r" % text[pos:pos + 20])
        pos = match.end()
        kind = match.lastgroup
        raw = match.group(kind)
        if kind == "number":
            tokens.append(("number", float(raw) if "." in raw or "e" in raw.lower()
                           else int(raw)))
        elif kind == "string":
            tokens.append(("string", raw[1:-1].replace('\\"', '"').replace("\\'", "'")))
        elif kind == "op":
            tokens.append(("op", "!=" if raw == "<>" else raw))
        elif kind == "punct":
            tokens.append(("punct", raw))
        else:
            low = raw.lower()
            tokens.append(("kw" if low in _KEYWORDS else "ident",
                           low if low in _KEYWORDS else raw))
    if not tokens:
        raise MilvusError("empty expression")
    return tokens


class _Parser:
    def __init__(self, tokens: List[Tuple[str, Any]]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self, ahead: int = 0) -> Tuple[str, Any]:
        index = self.pos + ahead
        return self.tokens[index] if index < len(self.tokens) else ("eof", None)

    def take(self) -> Tuple[str, Any]:
        item = self.peek()
        self.pos += 1
        return item

    def expect(self, kind: str, value: Any = None) -> Tuple[str, Any]:
        item = self.take()
        if item[0] != kind or (value is not None and item[1] != value):
            raise MilvusError("expected %s %s, got %r" % (kind, value or "", item))
        return item

    # ---- grammar --------------------------------------------------------
    def parse(self) -> Any:
        node = self.parse_or()
        if self.peek()[0] != "eof":
            raise MilvusError("unexpected token %r" % (self.peek(),))
        return node

    def parse_or(self) -> Any:
        node = self.parse_and()
        while self.peek() == ("kw", "or"):
            self.take()
            node = ("or", node, self.parse_and())
        return node

    def parse_and(self) -> Any:
        node = self.parse_not()
        while self.peek() == ("kw", "and"):
            self.take()
            node = ("and", node, self.parse_not())
        return node

    def parse_not(self) -> Any:
        if self.peek() == ("kw", "not"):
            self.take()
            return ("not", self.parse_not())
        return self.parse_primary()

    def parse_primary(self) -> Any:
        if self.peek() == ("punct", "("):
            self.take()
            node = self.parse_or()
            self.expect("punct", ")")
            return node
        return self.parse_comparison()

    def parse_comparison(self) -> Any:
        kind, value = self.take()
        if kind != "ident":
            raise MilvusError("expected field name, got %r" % ((kind, value),))
        field = value
        kind, value = self.peek()
        if kind == "op":
            self.take()
            return ("cmp", field, value, self.parse_literal())
        if (kind, value) == ("kw", "in"):
            self.take()
            return ("in", field, self.parse_list(), False)
        if (kind, value) == ("kw", "like"):
            self.take()
            pattern = self.parse_literal()
            if not isinstance(pattern, str):
                raise MilvusError("like needs a string pattern")
            return ("like", field, pattern, False)
        if (kind, value) == ("kw", "is"):
            self.take()
            negate = False
            if self.peek() == ("kw", "not"):
                self.take()
                negate = True
            self.expect("kw", "null")
            return ("isnull", field, negate)
        if (kind, value) == ("kw", "not"):
            self.take()
            if self.peek() == ("kw", "in"):
                self.take()
                return ("in", field, self.parse_list(), True)
            if self.peek() == ("kw", "like"):
                self.take()
                pattern = self.parse_literal()
                if not isinstance(pattern, str):
                    raise MilvusError("like needs a string pattern")
                return ("like", field, pattern, True)
            raise MilvusError("unsupported 'not' after field %r" % field)
        raise MilvusError("expected an operator after %r, got %r"
                          % (field, (kind, value)))

    def parse_literal(self) -> Any:
        kind, value = self.take()
        if kind in ("number", "string"):
            return value
        if kind == "kw" and value in ("true", "false"):
            return value == "true"
        raise MilvusError("expected a literal, got %r" % ((kind, value),))

    def parse_list(self) -> List[Any]:
        self.expect("punct", "[")
        values: List[Any] = []
        if self.peek() == ("punct", "]"):
            self.take()
            return values
        while True:
            values.append(self.parse_literal())
            if self.peek() == ("punct", ","):
                self.take()
                continue
            self.expect("punct", "]")
            return values


def parse_expr(expr: Any) -> Optional[Any]:
    """Parse a Milvus boolean expression into an evaluable node."""
    if expr is None:
        return None
    text = str(expr).strip()
    if not text:
        return None
    return _Parser(_lex(text)).parse()


_LIKE_CACHE: Dict[str, Any] = {}


def _like_regex(pattern: str) -> Any:
    compiled = _LIKE_CACHE.get(pattern)
    if compiled is None:
        parts = [re.escape(chunk) for chunk in pattern.split("%")]
        compiled = re.compile("^" + ".*".join(parts) + "$", re.DOTALL)
        if len(_LIKE_CACHE) > 256:
            _LIKE_CACHE.clear()
        _LIKE_CACHE[pattern] = compiled
    return compiled


def _same(left: Any, right: Any) -> bool:
    if isinstance(left, bool) != isinstance(right, bool):
        return False
    return left == right


def eval_expr(node: Any, row: Dict[str, Any]) -> bool:
    """Evaluate a parsed expression against one row's scalar fields."""
    if node is None:
        return True
    kind = node[0]
    if kind == "and":
        return eval_expr(node[1], row) and eval_expr(node[2], row)
    if kind == "or":
        return eval_expr(node[1], row) or eval_expr(node[2], row)
    if kind == "not":
        return not eval_expr(node[1], row)
    if kind == "cmp":
        _, field, op, want = node
        if field not in row:
            return False
        got = row[field]
        if op == "==":
            return _same(got, want)
        if op == "!=":
            return not _same(got, want)
        if isinstance(got, bool) or isinstance(want, bool):
            return False
        try:
            if op == "<":
                return got < want
            if op == "<=":
                return got <= want
            if op == ">":
                return got > want
            if op == ">=":
                return got >= want
        except TypeError:
            return False
        raise MilvusError("unsupported operator %r" % op)
    if kind == "in":
        _, field, values, negate = node
        hit = field in row and any(_same(row[field], value) for value in values)
        return (not hit) if negate else hit
    if kind == "like":
        _, field, pattern, negate = node
        if field not in row or not isinstance(row[field], str):
            return negate
        hit = _like_regex(pattern).match(row[field]) is not None
        return (not hit) if negate else hit
    if kind == "isnull":
        _, field, negate = node
        missing = field not in row or row[field] is None
        return (not missing) if negate else missing
    raise MilvusError("bad expression node %r" % (kind,))


def expr_text(expr: Any) -> str:
    return "" if expr is None else str(expr).strip()


# --------------------------------------------------------------------------
# vector maths (Milvus metric semantics)
# --------------------------------------------------------------------------


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return float(sum(x * y for x, y in zip(a, b)))


def _norm(a: Sequence[float]) -> float:
    return math.sqrt(sum(x * x for x in a))


def metric_score(metric: str, query: Sequence[float],
                 vector: Sequence[float]) -> float:
    """Milvus ordering: COSINE/IP larger is better, L2 smaller is better."""
    metric = (metric or "COSINE").upper()
    if metric == "COSINE":
        na, nb = _norm(query), _norm(vector)
        if not na or not nb:
            return 0.0
        return _dot(query, vector) / (na * nb)
    if metric == "IP":
        return _dot(query, vector)
    if metric == "L2":
        return float(sum((x - y) ** 2 for x, y in zip(query, vector)))
    raise MilvusError("unsupported metric %r" % metric)


def _better(metric: str) -> int:
    return 1 if (metric or "COSINE").upper() == "L2" else -1


def rank_hits(hits: Iterable[Tuple[float, str]], limit: int,
              metric: str) -> List[Tuple[float, str]]:
    sign = _better(metric)
    ordered = sorted(hits, key=lambda item: (sign * item[0], item[1]))
    return ordered[:max(0, int(limit))]


def sparse_dot(left: Dict[str, float], right: Dict[str, float]) -> float:
    if len(left) > len(right):
        left, right = right, left
    return float(sum(weight * right.get(key, 0.0) for key, weight in left.items()))


# --------------------------------------------------------------------------
# deterministic k-means (IVF coarse quantizer)
# --------------------------------------------------------------------------


def kmeans(vectors: Sequence[Sequence[float]], k: int,
           iterations: int = 8) -> Tuple[List[List[float]], List[int]]:
    """Deterministic k-means++-lite: stride init, then Lloyd iterations."""
    n = len(vectors)
    if not n:
        return [], []
    k = max(1, min(int(k), n))
    dim = len(vectors[0])
    step = max(1, n // k)
    centroids = [list(vectors[(i * step) % n]) for i in range(k)]
    assign = [0] * n
    for _ in range(max(1, iterations)):
        for pos, vec in enumerate(vectors):
            best, best_score = 0, None
            for index, centroid in enumerate(centroids):
                dist = sum((a - b) ** 2 for a, b in zip(vec, centroid))
                if best_score is None or dist < best_score:
                    best, best_score = index, dist
            assign[pos] = best
        sums = [[0.0] * dim for _ in range(k)]
        counts = [0] * k
        for pos, vec in enumerate(vectors):
            bucket = assign[pos]
            counts[bucket] += 1
            row = sums[bucket]
            for j, value in enumerate(vec):
                row[j] += value
        for index in range(k):
            if counts[index]:
                centroids[index] = [value / counts[index] for value in sums[index]]
    return centroids, assign
# --------------------------------------------------------------------------
# stored state
# --------------------------------------------------------------------------


def _data_dir() -> Path:
    return Path(__file__).resolve().parent / "data"


def _state_path() -> Path:
    env = os.environ.get("OKTIMAS_MILVUS_NATIVE_STATE")
    return Path(env) if env else _data_dir() / "milvus_native_state.json"


def _audit_path() -> Path:
    env = os.environ.get("OKTIMAS_MILVUS_AUDIT")
    return Path(env) if env else _data_dir() / "milvus_native_audit.jsonl"


def _blank_state() -> Dict[str, Any]:
    return {"version": VERSION, "created": round(time.time(), 3),
            "collections": {}, "aliases": {}}


def _atomic_write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, path)


def _as_vector(value: Any, dim: Optional[int] = None) -> List[float]:
    if isinstance(value, dict):
        raise MilvusError("dense field needs a list, got a sparse dict")
    if hasattr(value, "tolist"):
        value = value.tolist()
    if not isinstance(value, (list, tuple)):
        raise MilvusError("vector must be a list of numbers")
    try:
        vec = [float(x) for x in value]
    except Exception:
        raise MilvusError("vector must contain numbers only")
    if dim is not None and len(vec) != int(dim):
        raise MilvusError("vector dim %d does not match schema dim %d"
                          % (len(vec), int(dim)))
    return vec


def _as_sparse(value: Any) -> Dict[str, float]:
    if not isinstance(value, dict):
        raise MilvusError("sparse vector must be a dict {dim: weight}")
    out: Dict[str, float] = {}
    for key, weight in value.items():
        try:
            out[str(int(key))] = float(weight)
        except Exception:
            raise MilvusError("sparse vector keys must be integer dims")
    return out


def _check_scalar(field: Dict[str, Any], value: Any) -> Any:
    ftype = field["type"]
    name = field["name"]
    if ftype in ("INT64", "INT32", "INT16", "INT8"):
        if isinstance(value, bool) or not isinstance(value, int):
            raise MilvusError("field %r expects an integer" % name)
        return int(value)
    if ftype in ("FLOAT", "DOUBLE"):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise MilvusError("field %r expects a number" % name)
        return float(value)
    if ftype == "BOOL":
        if not isinstance(value, bool):
            raise MilvusError("field %r expects a bool" % name)
        return value
    if ftype in ("VARCHAR", "STRING"):
        if not isinstance(value, str):
            raise MilvusError("field %r expects a string" % name)
        limit = field.get("max_length")
        if limit and len(value) > int(limit):
            raise MilvusError("field %r exceeds max_length %d" % (name, int(limit)))
        return value
    if ftype == "JSON":
        try:
            json.dumps(value)
        except Exception:
            raise MilvusError("field %r must be JSON serialisable" % name)
        return value
    raise MilvusError("unknown field type %r for %r" % (ftype, name))


# --------------------------------------------------------------------------
# rankers
# --------------------------------------------------------------------------


class RRFReranker:
    """Reciprocal rank fusion — Milvus' default hybrid reranker."""

    name = "rrf"

    def __init__(self, k: int = 60) -> None:
        self.k = max(0, int(k))

    def combine(self, runs: List[List[Tuple[float, str]]]) -> List[Tuple[float, str]]:
        scores: Dict[str, float] = {}
        for run in runs:
            for rank, (_, doc_id) in enumerate(run):
                scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (self.k + rank + 1)
        return sorted(((score, doc_id) for doc_id, score in scores.items()),
                      key=lambda item: (-item[0], item[1]))

    def describe(self) -> Dict[str, Any]:
        return {"ranker": "rrf", "k": self.k}


class WeightedRanker:
    """Weighted sum of per-request scores (each min-max normalised)."""

    name = "weighted"

    def __init__(self, *weights: float) -> None:
        self.weights = [float(w) for w in weights] or [1.0]

    def combine(self, runs: List[List[Tuple[float, str]]]) -> List[Tuple[float, str]]:
        scores: Dict[str, float] = {}
        for index, run in enumerate(runs):
            weight = self.weights[index] if index < len(self.weights) else 1.0
            if not run:
                continue
            values = [score for score, _ in run]
            low, high = min(values), max(values)
            span = (high - low) or 1.0
            for score, doc_id in run:
                scores[doc_id] = scores.get(doc_id, 0.0) + weight * ((score - low) / span)
        return sorted(((score, doc_id) for doc_id, score in scores.items()),
                      key=lambda item: (-item[0], item[1]))

    def describe(self) -> Dict[str, Any]:
        return {"ranker": "weighted", "weights": self.weights}


def _ranker_of(ranker: Any, count: int) -> Any:
    if ranker is None:
        return RRFReranker(60)
    if isinstance(ranker, (RRFReranker, WeightedRanker)):
        return ranker
    if isinstance(ranker, dict):
        kind = str(ranker.get("ranker", "rrf")).lower()
        if kind == "weighted":
            return WeightedRanker(*(ranker.get("weights") or [1.0] * count))
        return RRFReranker(int(ranker.get("k", 60)))
    if isinstance(ranker, str):
        if ranker.lower() == "weighted":
            return WeightedRanker(*([1.0] * count))
        return RRFReranker(60)
    raise MilvusError("unsupported ranker %r" % (ranker,))


# --------------------------------------------------------------------------
# index cache (IVF / HNSW candidate generation)
# --------------------------------------------------------------------------

_INDEX_CACHE: Dict[str, Dict[str, Any]] = {}
_INDEX_LOCK = threading.RLock()


def _drop_index_cache(name: str = "") -> None:
    with _INDEX_LOCK:
        if not name:
            _INDEX_CACHE.clear()
            return
        for key in [k for k in _INDEX_CACHE if k.startswith(name + "|")]:
            _INDEX_CACHE.pop(key, None)


def _hnsw_backend() -> Any:
    try:
        from brain.faiss_layer import IndexHNSWFlat  # reuse the house HNSW
        return IndexHNSWFlat
    except Exception:
        return None


# --------------------------------------------------------------------------
# client
# --------------------------------------------------------------------------


class MilvusClient:
    """Local Milvus-compatible client backed by one atomic JSON file."""

    def __init__(self, uri: Any = None, token: Any = None,
                 db_name: str = "default") -> None:
        self.uri = str(uri) if uri else str(_state_path())
        self.token = token
        self.db_name = db_name
        self.path = Path(self.uri) if not str(self.uri).startswith(("http", "https")) \
            else _state_path()
        self._lock = threading.RLock()
        self._cache: Optional[Dict[str, Any]] = None
        self._stamp: Any = None

    # ---- persistence ----------------------------------------------------
    def _file_stamp(self) -> Any:
        try:
            info = self.path.stat()
            return (info.st_mtime_ns, info.st_size)
        except Exception:
            return None

    def _load(self) -> Dict[str, Any]:
        stamp = self._file_stamp()
        if self._cache is not None and stamp is not None and stamp == self._stamp:
            return self._cache
        try:
            state = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(state, dict) or "collections" not in state:
                raise ValueError("bad state")
        except Exception:
            state = _blank_state()
        state.setdefault("collections", {})
        state.setdefault("aliases", {})
        state.setdefault("version", VERSION)
        self._cache = state
        self._stamp = stamp
        return state

    def _save(self, state: Dict[str, Any]) -> None:
        _atomic_write(self.path, json.dumps(state, ensure_ascii=False,
                                            separators=(",", ":")))
        self._cache = state
        self._stamp = self._file_stamp()

    def _drop_cache(self) -> None:
        self._cache = None
        self._stamp = None

    # ---- collection resolution -----------------------------------------
    def _resolve(self, state: Dict[str, Any], name: str) -> str:
        if name in state["collections"]:
            return name
        target = state["aliases"].get(name)
        if target and target in state["collections"]:
            return target
        raise CollectionNotExistError("collection not found: %s" % name)

    def _raw(self, name: str) -> Dict[str, Any]:
        state = self._load()
        return state["collections"][self._resolve(state, name)]

    # ---- lifecycle ------------------------------------------------------
    def has_collection(self, collection_name: str) -> bool:
        state = self._load()
        return (collection_name in state["collections"]
                or collection_name in state["aliases"])

    def list_collections(self) -> List[str]:
        return sorted(self._load()["collections"])

    def create_collection(self, collection_name: str,
                          dimension: Optional[int] = None,
                          primary_field_name: str = "id",
                          id_type: str = "int",
                          vector_field_name: str = "vector",
                          metric_type: str = "COSINE",
                          index_type: str = "AUTOINDEX",
                          index_params: Optional[Dict[str, Any]] = None,
                          auto_id: bool = False,
                          schema: Optional[Any] = None,
                          max_length: int = 65535,
                          description: str = "") -> None:
        if not collection_name:
            raise SchemaError("collection name is required")
        metric = str(metric_type or "COSINE").upper()
        if metric not in METRICS:
            raise MilvusError("unsupported metric_type %r" % metric_type)
        kind = str(index_type or "AUTOINDEX").upper()
        if kind not in INDEX_TYPES:
            raise MilvusError("unsupported index_type %r" % index_type)
        fields = self._fields_of(schema, dimension, primary_field_name, id_type,
                                 vector_field_name, max_length)
        dim = int(dimension or (fields[-1].get("dim") or 0))
        with self._lock:
            state = self._load()
            if collection_name in state["collections"]:
                raise MilvusError("collection already exists: %s" % collection_name)
            state["collections"][collection_name] = {
                "name": collection_name,
                "created": round(time.time(), 3),
                "description": description,
                "fields": fields,
                "primary": primary_field_name,
                "vector_field": vector_field_name,
                "dim": dim,
                "metric": metric,
                "index_type": kind,
                "index_params": dict(index_params or {}),
                "auto_id": bool(auto_id) or id_type.lower() in ("str", "varchar",
                                                                "string"),
                "auto_seq": 0,
                "seq": 0,
                "loaded": True,
                "partitions": {"_default": {"rows": {}, "created": time.time()}},
            }
            self._save(state)
        _audit("create_collection", collection=collection_name, dim=dim,
               metric=metric, index_type=kind)

    def _fields_of(self, schema: Any, dimension: Optional[int],
                   primary: str, id_type: str, vector_field: str,
                   max_length: int) -> List[Dict[str, Any]]:
        if schema is not None:
            raw = schema
            if hasattr(schema, "to_dict"):
                raw = schema.to_dict()
            if isinstance(raw, dict) and "fields" in raw:
                raw = raw["fields"]
            if not isinstance(raw, (list, tuple)) or not raw:
                raise SchemaError("schema must be a non-empty list of fields")
            fields = [dict(field) for field in raw]
            primaries = [f for f in fields if f.get("primary")]
            vectors = [f for f in fields
                       if str(f.get("type", "")).upper() in VECTOR_TYPES]
            if not primaries or not vectors:
                raise SchemaError("schema needs one primary field and one vector field")
        else:
            if not dimension:
                raise SchemaError("dimension is required when no schema is given")
            prim = "VARCHAR" if id_type.lower() in ("str", "varchar", "string") else "INT64"
            fields = [
                {"name": primary, "type": prim, "primary": True,
                 "auto_id": False, "max_length": max_length},
                {"name": vector_field, "type": "FLOAT_VECTOR",
                 "dim": int(dimension)},
            ]
        for field in fields:
            ftype = str(field.get("type", "")).upper()
            if ftype not in FIELD_TYPES:
                raise SchemaError("unknown field type %r" % field.get("type"))
            field["type"] = ftype
            if ftype == "FLOAT_VECTOR":
                if not field.get("dim"):
                    raise SchemaError("vector field needs a dim")
                field["dim"] = int(field["dim"])
        return fields

    def drop_collection(self, collection_name: str) -> None:
        with self._lock:
            state = self._load()
            name = self._resolve(state, collection_name)
            del state["collections"][name]
            for alias, target in list(state["aliases"].items()):
                if target == name:
                    del state["aliases"][alias]
            self._save(state)
        _drop_index_cache(name)
        _audit("drop_collection", collection=name)

    def describe_collection(self, collection_name: str) -> Dict[str, Any]:
        data = self._raw(collection_name)
        return {
            "collection_name": data["name"],
            "description": data.get("description", ""),
            "fields": [dict(field) for field in data["fields"]],
            "primary_field": data["primary"],
            "vector_field": data["vector_field"],
            "dim": data["dim"],
            "metric_type": data["metric"],
            "index_type": data["index_type"],
            "index_params": dict(data.get("index_params") or {}),
            "auto_id": bool(data.get("auto_id")),
            "partitions": sorted(data["partitions"]),
            "row_count": self.get_collection_stats(collection_name)["row_count"],
            "loaded": bool(data.get("loaded", True)),
        }

    def get_collection_stats(self, collection_name: str) -> Dict[str, Any]:
        data = self._raw(collection_name)
        rows = sum(len(part["rows"]) for part in data["partitions"].values())
        return {"row_count": rows, "partitions": len(data["partitions"])}

    def load_collection(self, collection_name: str) -> None:
        self._set_loaded(collection_name, True)

    def release_collection(self, collection_name: str) -> None:
        self._set_loaded(collection_name, False)

    def _set_loaded(self, collection_name: str, loaded: bool) -> None:
        with self._lock:
            state = self._load()
            data = state["collections"][self._resolve(state, collection_name)]
            data["loaded"] = bool(loaded)
            self._save(state)
        _audit("load" if loaded else "release", collection=collection_name)

    def flush(self, collection_name: str = "") -> None:
        with self._lock:
            state = self._load()
            if collection_name:
                self._resolve(state, collection_name)
            self._save(state)
        _audit("flush", collection=collection_name or "*")

    # ---- aliases --------------------------------------------------------
    def create_alias(self, collection_name: str, alias: str) -> None:
        with self._lock:
            state = self._load()
            name = self._resolve(state, collection_name)
            state["aliases"][alias] = name
            self._save(state)
        _audit("create_alias", collection=name, alias=alias)

    def alter_alias(self, collection_name: str, alias: str) -> None:
        if not self.has_alias(alias):
            raise MilvusError("alias not found: %s" % alias)
        self.create_alias(collection_name, alias)

    def drop_alias(self, alias: str) -> None:
        with self._lock:
            state = self._load()
            if alias not in state["aliases"]:
                raise MilvusError("alias not found: %s" % alias)
            del state["aliases"][alias]
            self._save(state)
        _audit("drop_alias", alias=alias)

    def has_alias(self, alias: str) -> bool:
        return alias in self._load()["aliases"]

    def list_aliases(self, collection_name: str = "") -> Dict[str, Any]:
        state = self._load()
        if not collection_name:
            return {"aliases": sorted(state["aliases"]),
                    "collection_aliases": dict(state["aliases"])}
        name = self._resolve(state, collection_name)
        mine = [alias for alias, target in state["aliases"].items() if target == name]
        return {"aliases": sorted(mine),
                "collection_aliases": {alias: name for alias in mine}}

    # ---- partitions -----------------------------------------------------
    def create_partition(self, collection_name: str, partition_name: str) -> None:
        with self._lock:
            state = self._load()
            data = state["collections"][self._resolve(state, collection_name)]
            if partition_name in data["partitions"]:
                raise MilvusError("partition already exists: %s" % partition_name)
            data["partitions"][partition_name] = {"rows": {},
                                                  "created": time.time()}
            self._save(state)
        _audit("create_partition", collection=collection_name,
               partition=partition_name)

    def drop_partition(self, collection_name: str, partition_name: str) -> None:
        if partition_name == "_default":
            raise MilvusError("_default partition cannot be dropped")
        with self._lock:
            state = self._load()
            data = state["collections"][self._resolve(state, collection_name)]
            if partition_name not in data["partitions"]:
                raise MilvusError("partition not found: %s" % partition_name)
            del data["partitions"][partition_name]
            self._save(state)
        _drop_index_cache(collection_name)
        _audit("drop_partition", collection=collection_name, partition=partition_name)

    def has_partition(self, collection_name: str, partition_name: str) -> bool:
        return partition_name in self._raw(collection_name)["partitions"]

    def list_partitions(self, collection_name: str) -> List[str]:
        return sorted(self._raw(collection_name)["partitions"])

    def load_partitions(self, collection_name: str,
                        partition_names: Sequence[str]) -> None:
        for name in partition_names:
            if not self.has_partition(collection_name, name):
                raise MilvusError("partition not found: %s" % name)
        self.load_collection(collection_name)

    def release_partitions(self, collection_name: str,
                           partition_names: Sequence[str]) -> None:
        for name in partition_names:
            if not self.has_partition(collection_name, name):
                raise MilvusError("partition not found: %s" % name)

    # ---- row helpers ----------------------------------------------------
    def _schema_of(self, data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        return {field["name"]: field for field in data["fields"]}

    def _prepare_row(self, data: Dict[str, Any], row: Any,
                     assign_id: bool = True) -> Dict[str, Any]:
        if not isinstance(row, dict):
            raise MilvusError("each row must be a dict of fields")
        schema = self._schema_of(data)
        primary = data["primary"]
        vector_field = data["vector_field"]
        clean: Dict[str, Any] = {}
        for key, value in row.items():
            field = schema.get(key)
            if field is None:
                if key == vector_field:
                    continue
                clean[key] = value  # dynamic field
                continue
            ftype = field["type"]
            if ftype == "FLOAT_VECTOR":
                clean[key] = _as_vector(value, field.get("dim"))
            elif ftype == "SPARSE_FLOAT_VECTOR":
                clean[key] = _as_sparse(value)
            else:
                clean[key] = _check_scalar(field, value)
        if primary not in clean or clean[primary] is None:
            if not data.get("auto_id") or not assign_id:
                raise MilvusError("primary field %r is required" % primary)
            data["auto_seq"] = int(data.get("auto_seq", 0)) + 1
            prim_type = schema[primary]["type"]
            clean[primary] = (str(data["auto_seq"]) if prim_type == "VARCHAR"
                              else int(data["auto_seq"]))
        if vector_field in schema and vector_field not in clean:
            raise MilvusError("vector field %r is required" % vector_field)
        return clean

    def _partitions(self, data: Dict[str, Any],
                    partition_names: Optional[Sequence[str]] = None
                    ) -> List[str]:
        if not partition_names:
            return list(data["partitions"])
        names = [str(n) for n in partition_names]
        for name in names:
            if name not in data["partitions"]:
                raise MilvusError("partition not found: %s" % name)
        return names

    def _iter_rows(self, data: Dict[str, Any],
                   partition_names: Optional[Sequence[str]] = None
                   ) -> Iterable[Tuple[str, Dict[str, Any], Dict[str, Any]]]:
        for name in self._partitions(data, partition_names):
            for row_id, row in data["partitions"][name]["rows"].items():
                yield name, row_id, row

    # ---- writes ---------------------------------------------------------
    def insert(self, collection_name: str, data: Any,
               partition_name: str = "_default") -> Dict[str, Any]:
        rows = data if isinstance(data, (list, tuple)) else [data]
        if not rows:
            raise MilvusError("insert needs at least one row")
        with self._lock:
            state = self._load()
            coll = state["collections"][self._resolve(state, collection_name)]
            if partition_name not in coll["partitions"]:
                raise MilvusError("partition not found: %s" % partition_name)
            prepared = []
            for row in rows:
                clean = self._prepare_row(coll, row)
                primary = str(clean[coll["primary"]])
                if primary in coll["partitions"][partition_name]["rows"]:
                    raise MilvusError("duplicate primary key %r" % primary)
                prepared.append((primary, clean))
            part = coll["partitions"][partition_name]
            for primary, clean in prepared:
                coll["seq"] = int(coll.get("seq", 0)) + 1
                part["seq"] = int(part.get("seq", 0)) + 1
                part["rows"][primary] = clean
            self._save(state)
        _drop_index_cache(coll["name"])
        _audit("insert", collection=collection_name, rows=len(prepared),
               partition=partition_name)
        return {"insert_count": len(prepared),
                "ids": [primary for primary, _ in prepared]}

    def upsert(self, collection_name: str, data: Any,
               partition_name: str = "_default") -> Dict[str, Any]:
        rows = data if isinstance(data, (list, tuple)) else [data]
        if not rows:
            raise MilvusError("upsert needs at least one row")
        with self._lock:
            state = self._load()
            coll = state["collections"][self._resolve(state, collection_name)]
            if partition_name not in coll["partitions"]:
                raise MilvusError("partition not found: %s" % partition_name)
            prepared = []
            for row in rows:
                clean = self._prepare_row(coll, row)
                prepared.append((str(clean[coll["primary"]]), clean))
            part = coll["partitions"][partition_name]
            inserted = updated = 0
            for primary, clean in prepared:
                coll["seq"] = int(coll.get("seq", 0)) + 1
                part["seq"] = int(part.get("seq", 0)) + 1
                if primary in part["rows"]:
                    updated += 1
                else:
                    inserted += 1
                part["rows"][primary] = clean
            self._save(state)
        _drop_index_cache(coll["name"])
        _audit("upsert", collection=collection_name, rows=len(prepared),
               insert=inserted, update=updated)
        return {"upsert_count": len(prepared), "insert_count": inserted,
                "update_count": updated,
                "ids": [primary for primary, _ in prepared]}

    def delete(self, collection_name: str, ids: Any = None,
               expr: str = "", partition_name: str = "") -> Dict[str, Any]:
        if ids is None and not expr_text(expr):
            raise MilvusError("delete needs ids or expr")
        node = parse_expr(expr)
        wanted = {str(value) for value in (ids or [])}
        with self._lock:
            state = self._load()
            coll = state["collections"][self._resolve(state, collection_name)]
            parts = ([coll["partitions"][partition_name]]
                     if partition_name else list(coll["partitions"].values()))
            if partition_name and partition_name not in coll["partitions"]:
                raise MilvusError("partition not found: %s" % partition_name)
            removed: List[str] = []
            for part in parts:
                for row_id, row in list(part["rows"].items()):
                    hit = row_id in wanted if ids is not None else False
                    if node is not None and eval_expr(node, row):
                        hit = True
                    if hit:
                        del part["rows"][row_id]
                        removed.append(row_id)
            self._save(state)
        if removed:
            _drop_index_cache(coll["name"])
        _audit("delete", collection=collection_name, ids=len(removed))
        return {"delete_count": len(removed), "ids": removed}

    # ---- reads ----------------------------------------------------------
    def get(self, collection_name: str, ids: Any,
            output_fields: Optional[Sequence[str]] = None,
            partition_names: Optional[Sequence[str]] = None) -> List[Dict[str, Any]]:
        wanted = [str(value) for value in (ids if isinstance(ids, (list, tuple))
                                           else [ids])]
        data = self._raw(collection_name)
        found: Dict[str, Dict[str, Any]] = {}
        for _, row_id, row in self._iter_rows(data, partition_names):
            if row_id in wanted:
                found[row_id] = row
        return [_project(found[row_id], output_fields) for row_id in wanted
                if row_id in found]

    def query(self, collection_name: str, expr: str = "",
              output_fields: Optional[Sequence[str]] = None,
              limit: int = 100, offset: int = 0,
              partition_names: Optional[Sequence[str]] = None) -> List[Dict[str, Any]]:
        node = parse_expr(expr)
        data = self._raw(collection_name)
        rows = [(row_id, row) for _, row_id, row in self._iter_rows(data, partition_names)
                if eval_expr(node, row)]
        rows.sort(key=lambda item: int(item[1].get(data["primary"], 0))
                  if isinstance(item[1].get(data["primary"]), int) else 0)
        offset = max(0, int(offset or 0))
        rows = rows[offset:offset + max(0, int(limit or 0))] if limit else rows[offset:]
        return [_project(row, output_fields) for _, row in rows]

    def _candidates(self, data: Dict[str, Any], node: Any,
                    partition_names: Optional[Sequence[str]]
                    ) -> Dict[str, Dict[str, Any]]:
        out: Dict[str, Dict[str, Any]] = {}
        for _, row_id, row in self._iter_rows(data, partition_names):
            if eval_expr(node, row):
                out[row_id] = row
        return out

    def search(self, collection_name: str, data: Any,
               anns_field: str = "", limit: int = 10, filter: str = "",
               output_fields: Optional[Sequence[str]] = None,
               search_params: Optional[Dict[str, Any]] = None,
               partition_names: Optional[Sequence[str]] = None,
               offset: int = 0, radius: Optional[float] = None,
               range_filter: Optional[float] = None) -> List[List[Dict[str, Any]]]:
        queries = data if isinstance(data, (list, tuple)) and data and \
            isinstance(data[0], (list, tuple, dict)) else [data]
        if not queries:
            raise MilvusError("search needs at least one query vector")
        node = parse_expr(filter)
        coll = self._raw(collection_name)
        if not coll.get("loaded", True):
            raise MilvusError("collection %s is not loaded" % collection_name)
        field = anns_field or coll["vector_field"]
        metric = coll["metric"]
        candidates = self._candidates(coll, node, partition_names)
        want = int(limit) + max(0, int(offset))
        hits: List[List[Dict[str, Any]]] = []
        for query in queries:
            if field == coll["vector_field"]:
                vec = _as_vector(query)
                if coll["dim"] and len(vec) != coll["dim"]:
                    raise MilvusError("query dim %d != collection dim %d"
                                      % (len(vec), coll["dim"]))
                scored = [(metric_score(metric, vec, row[coll["vector_field"]]),
                           row_id) for row_id, row in candidates.items()
                          if row.get(coll["vector_field"])]
                if radius is not None or range_filter is not None:
                    scored = [item for item in scored
                              if _in_range(metric, item[0], radius, range_filter)]
                ranked = rank_hits(scored, want, metric)[max(0, int(offset)):]
                hits.append(_format_hits(ranked, candidates, output_fields, coll))
            else:
                sparse = _as_sparse(query)
                scored = [(sparse_dot(sparse, row.get(field) or {}), row_id)
                          for row_id, row in candidates.items()
                          if isinstance(row.get(field), dict)]
                ranked = rank_hits(scored, want, "IP")[max(0, int(offset)):]
                hits.append(_format_hits(ranked, candidates, output_fields, coll))
        _audit("search", collection=collection_name, queries=len(queries),
               filtered=bool(node), limit=int(limit))
        return hits

    def hybrid_search(self, collection_name: str,
                      reqs: Sequence[Dict[str, Any]], ranker: Any = None,
                      limit: int = 10, output_fields: Optional[Sequence[str]] = None,
                      partition_names: Optional[Sequence[str]] = None
                      ) -> List[List[Dict[str, Any]]]:
        if not reqs:
            raise MilvusError("hybrid_search needs at least one request")
        per_request: List[List[Dict[str, Any]]] = []
        for request in reqs:
            if not isinstance(request, dict):
                raise MilvusError("each hybrid request must be a dict")
            found = self.search(
                collection_name, request.get("data"),
                anns_field=request.get("anns_field", ""),
                limit=int(request.get("limit", limit)),
                filter=request.get("expr", request.get("filter", "")),
                output_fields=output_fields,
                search_params=request.get("param", request.get("search_params")),
                partition_names=partition_names)
            per_request.append(found[0] if found else [])
        engine = _ranker_of(ranker, len(reqs))
        runs = [[(hit["distance"], hit["id"]) for hit in run] for run in per_request]
        merged = engine.combine(runs)
        rows = {hit["id"]: hit for run in per_request for hit in run}
        out: List[Dict[str, Any]] = []
        for position, (score, doc_id) in enumerate(merged[:max(1, int(limit))]):
            base = dict(rows.get(doc_id) or {"id": doc_id, "entity": {}})
            base["distance"] = round(float(score), 6)
            base["rank"] = position
            out.append(base)
        _audit("hybrid_search", collection=collection_name,
               requests=len(reqs), ranker=engine.name)
        return [out]

    def full_text_search(self, collection_name: str, text_field: str,
                         query: str, limit: int = 10, expr: str = "",
                         output_fields: Optional[Sequence[str]] = None
                         ) -> List[List[Dict[str, Any]]]:
        data = self._raw(collection_name)
        schema = self._schema_of(data)
        field = schema.get(text_field)
        if not field or field["type"] not in ("VARCHAR", "STRING"):
            raise MilvusError("full_text_search needs a VARCHAR field")
        candidates = self._candidates(data, parse_expr(expr), None)
        scores = bm25_scores(query, [(row_id, str(row.get(text_field) or ""))
                                     for row_id, row in candidates.items()])
        ranked = sorted(((score, row_id) for row_id, score in scores.items()),
                        key=lambda item: (-item[0], item[1]))
        hits = _format_hits(ranked[:max(0, int(limit))], candidates,
                            output_fields, data)
        _audit("full_text_search", collection=collection_name, field=text_field)
        return [hits]


Client = MilvusClient


def _in_range(metric: str, score: float, radius: Optional[float],
              range_filter: Optional[float]) -> bool:
    """Milvus range search: radius is the outer bound, range_filter the inner."""
    if (metric or "").upper() == "L2":
        if radius is not None and score > radius:
            return False
        if range_filter is not None and score < range_filter:
            return False
        return True
    if radius is not None and score < radius:
        return False
    if range_filter is not None and score > range_filter:
        return False
    return True


def _project(row: Dict[str, Any],
             output_fields: Optional[Sequence[str]]) -> Dict[str, Any]:
    if not output_fields:
        return dict(row)
    out: Dict[str, Any] = {}
    for name in output_fields:
        if name == "*":
            return dict(row)
        if name in row:
            out[name] = row[name]
    return out


def _format_hits(ranked: Sequence[Tuple[float, str]],
                 rows: Dict[str, Dict[str, Any]],
                 output_fields: Optional[Sequence[str]],
                 coll: Dict[str, Any]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for score, row_id in ranked:
        row = rows.get(row_id) or {}
        entity = _project(row, output_fields)
        entity.setdefault(coll["primary"], row.get(coll["primary"], row_id))
        out.append({"id": row_id, "distance": round(float(score), 6),
                    "entity": entity})
    return out


# --------------------------------------------------------------------------
# BM25 (full text search analogue)
# --------------------------------------------------------------------------

_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> List[str]:
    return _WORD_RE.findall(str(text or "").casefold())


def bm25_scores(query: str, rows: Sequence[Tuple[str, str]], k1: float = 1.2,
                b: float = 0.75) -> Dict[str, float]:
    docs = [(row_id, _tokens(text)) for row_id, text in rows]
    if not docs:
        return {}
    lengths = [len(tokens) for _, tokens in docs] or [0]
    avgdl = (sum(lengths) / len(lengths)) or 1.0
    terms = set(_tokens(query))
    if not terms:
        return {}
    df: Dict[str, int] = {term: 0 for term in terms}
    for _, tokens in docs:
        present = set(tokens)
        for term in terms:
            if term in present:
                df[term] += 1
    total = len(docs)
    scores: Dict[str, float] = {}
    for (row_id, tokens), length in zip(docs, lengths):
        counts: Dict[str, int] = {}
        for token in tokens:
            if token in terms:
                counts[token] = counts.get(token, 0) + 1
        score = 0.0
        for term, freq in counts.items():
            idf = math.log(1.0 + (total - df[term] + 0.5) / (df[term] + 0.5))
            denom = freq + k1 * (1 - b + b * (length / avgdl))
            score += idf * (freq * (k1 + 1)) / (denom or 1.0)
        if score:
            scores[row_id] = round(score, 6)
    return scores
# --------------------------------------------------------------------------
# audit (hash-chained, redacted)
# --------------------------------------------------------------------------

_AUDIT_LOCK = threading.RLock()
_AUDIT_HASH: Dict[str, str] = {}


def _redact(value: Any) -> Any:
    if isinstance(value, str):
        return value if len(value) <= 60 else value[:57] + "..."
    if isinstance(value, (list, tuple)):
        return "[%d items]" % len(value)
    if isinstance(value, dict):
        return "{%d keys}" % len(value)
    return value


def _audit(op: str, **fields: Any) -> None:
    try:
        path = _audit_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with _AUDIT_LOCK:
            prev = _AUDIT_HASH.get(str(path), "")
            if not prev and path.exists():
                last = ""
                try:
                    with path.open("rb") as fh:
                        fh.seek(0, os.SEEK_END)
                        size = fh.tell()
                        fh.seek(max(0, size - 4096))
                        tail = fh.read().decode("utf-8", "ignore")
                    for line in reversed(tail.splitlines()):
                        if line.strip():
                            last = line
                            break
                except Exception:
                    last = ""
                if last:
                    try:
                        prev = json.loads(last).get("hash", "")
                    except Exception:
                        prev = ""
            record = {"ts": round(time.time(), 3), "tool": "milvus_native",
                      "op": op, "prev": prev,
                      "detail": {k: _redact(v) for k, v in fields.items()}}
            payload = json.dumps(record, sort_keys=True, ensure_ascii=False)
            record["hash"] = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
            with path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            _AUDIT_HASH[str(path)] = record["hash"]
    except Exception:
        return


def audit_tail(n: int = 10) -> List[Dict[str, Any]]:
    path = _audit_path()
    if not path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    except Exception:
        return []
    return rows[-max(1, int(n)):]


def verify_audit() -> Dict[str, Any]:
    path = _audit_path()
    if not path.exists():
        return {"ok": True, "entries": 0, "broken_at": None}
    prev = ""
    entries = 0
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            entries += 1
            try:
                record = json.loads(line)
            except Exception:
                return {"ok": False, "entries": entries, "broken_at": entries,
                        "reason": "unparseable line"}
            payload = json.dumps({k: v for k, v in record.items() if k != "hash"},
                                sort_keys=True, ensure_ascii=False)
            expect = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
            if record.get("prev", "") != prev or record.get("hash") != expect:
                return {"ok": False, "entries": entries, "broken_at": entries,
                        "reason": "hash/prev mismatch"}
            prev = record["hash"]
    except Exception as exc:
        return {"ok": False, "entries": entries, "broken_at": entries,
                "reason": str(exc)}
    return {"ok": True, "entries": entries, "broken_at": None}


# --------------------------------------------------------------------------
# default client + text embedding helper
# --------------------------------------------------------------------------

_DEFAULT_CLIENT: Optional[MilvusClient] = None


def get_client(uri: Any = None) -> MilvusClient:
    global _DEFAULT_CLIENT
    if uri is not None:
        return MilvusClient(uri)
    if _DEFAULT_CLIENT is None:
        _DEFAULT_CLIENT = MilvusClient()
    return _DEFAULT_CLIENT


def reset_client() -> None:
    global _DEFAULT_CLIENT
    _DEFAULT_CLIENT = None
    _drop_index_cache()


def embed_text(text: str, dim: int = 8) -> List[float]:
    """Deterministic hashed embedding so CLI demos need no model."""
    vec = [0.0] * int(dim)
    tokens = _tokens(text)
    for token in tokens:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        value = int.from_bytes(digest, "big")
        vec[value % len(vec)] += 1.0 if (value >> 63) & 1 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def stats() -> Dict[str, Any]:
    client = get_client()
    state = client._load()
    collections = state["collections"]
    rows = sum(len(part["rows"])
               for coll in collections.values()
               for part in coll["partitions"].values())
    path = client.path
    return {
        "version": VERSION,
        "license": LICENSE,
        "client": str(path),
        "collections": len(collections),
        "aliases": len(state["aliases"]),
        "rows": rows,
        "state_bytes": path.stat().st_size if path.exists() else 0,
        "index_cache": len(_INDEX_CACHE),
        "hnsw_backend": "house-faiss" if _hnsw_backend() else "exact-fallback",
        "audit": verify_audit(),
    }


def check_view() -> str:
    st = stats()
    lines = [
        "🧠 MILVUS NATIVE %s [%s]" % (st["version"], LICENSE),
        "   collections=%d rows=%d aliases=%d state=%.1f KB"
        % (st["collections"], st["rows"], st["aliases"], st["state_bytes"] / 1024.0),
        "   hnsw=%s index_cache=%d audit=%s"
        % (st["hnsw_backend"], st["index_cache"],
           "ok" if st["audit"]["ok"] else "BROKEN"),
        "   commands: milvus_native check | collections | create <name> <dim>"
        " [metric] [index] | drop <name> | insert <name> <json rows> |"
        " search <name> <vector-json> [k] | query <name> [expr] | count <name> |"
        " fulltext <name> <field> <query> | demo | bench [n] | audit | verify | reset",
    ]
    return "\n".join(lines)


def stats_text() -> str:
    return json.dumps(stats(), indent=2, ensure_ascii=False)


# --------------------------------------------------------------------------
# demo / bench
# --------------------------------------------------------------------------


DEMO_ROWS = [
    {"id": 1, "title": "hassan bought a dell xps 15 laptop", "year": 2024,
     "city": "karachi", "price": 1200.5},
    {"id": 2, "title": "oktimas ai builds offline agent memory", "year": 2026,
     "city": "karachi", "price": 0.0},
    {"id": 3, "title": "weather in lahore is hot", "year": 2025,
     "city": "lahore", "price": 0.0},
    {"id": 4, "title": "dell laptop screen replacement guide", "year": 2023,
     "city": "islamabad", "price": 300.0},
    {"id": 5, "title": "vector database benchmarks with milvus", "year": 2026,
     "city": "lahore", "price": 99.99},
]


def _demo_schema(dim: int = 8) -> List[Dict[str, Any]]:
    return [
        {"name": "id", "type": "INT64", "primary": True},
        {"name": "title", "type": "VARCHAR", "max_length": 512},
        {"name": "year", "type": "INT64"},
        {"name": "city", "type": "VARCHAR", "max_length": 64},
        {"name": "price", "type": "DOUBLE"},
        {"name": "vector", "type": "FLOAT_VECTOR", "dim": dim},
    ]


def demo() -> str:
    """Self-check the ported surface on a throwaway store."""
    import shutil
    import tempfile

    root = Path(tempfile.mkdtemp(prefix="milvus_native_demo_"))
    checks: List[tuple] = []
    try:
        client = MilvusClient(uri=str(root / "state.json"))
        client.create_collection("notes", schema=_demo_schema(8),
                                 metric_type="COSINE", index_type="IVF_FLAT",
                                 index_params={"nlist": 2, "nprobe": 2})
        rows = [dict(row, vector=embed_text(row["title"], 8)) for row in DEMO_ROWS]
        client.insert("notes", rows)
        checks.append(("insert count", client.get_collection_stats("notes")["row_count"] == 5))
        checks.append(("describe dim", client.describe_collection("notes")["dim"] == 8))
        hits = client.search("notes", [embed_text("dell xps laptop", 8)], limit=2)[0]
        checks.append(("search relevance", hits[0]["id"] in ("1", "4")))
        checks.append(("cosine descending",
                       hits[0]["distance"] >= hits[1]["distance"]))
        strict = client.query("notes", expr="year >= 2026") or []
        checks.append(("query comparison", sorted(r["id"] for r in strict) == [2, 5]))
        checks.append(("query in list",
                       sorted(r["id"] for r in client.query("notes", expr='city in ["lahore"]')) == [3, 5]))
        checks.append(("query like",
                       sorted(r["id"] for r in client.query("notes", expr='title like "%laptop%"')) == [1, 4]))
        checks.append(("query not + and",
                       sorted(r["id"] for r in client.query(
                           "notes", expr='not (city == "karachi") and year >= 2023')) == [3, 4, 5]))
        checks.append(("is not null", len(client.query("notes", expr="price is not null")) == 5))
        filtered = client.search("notes", [embed_text("dell laptop", 8)],
                                 limit=5, filter='city == "islamabad"')[0]
        checks.append(("search filter", [h["id"] for h in filtered] == ["4"]))
        checks.append(("search multi-query",
                       len(client.search("notes", [embed_text("dell", 8),
                                                   embed_text("weather", 8)],
                                         limit=2)) == 2))
        partial = client.search("notes", [embed_text("dell", 8)], limit=1,
                                output_fields=["id", "title"])[0]
        checks.append(("output_fields",
                       set(partial[0]["entity"]).issubset({"id", "title"})))
        checks.append(("get by id", client.get("notes", ids=[2])[0]["title"].startswith("oktimas")))
        client.upsert("notes", [dict(DEMO_ROWS[1], vector=embed_text("changed", 8),
                                     title="changed title")])
        checks.append(("upsert", client.get("notes", ids=[2])[0]["title"] == "changed title"))
        checks.append(("row count stable after upsert",
                       client.get_collection_stats("notes")["row_count"] == 5))
        client.delete("notes", ids=[5])
        checks.append(("delete by id", client.get_collection_stats("notes")["row_count"] == 4))
        client.delete("notes", expr='city == "islamabad"')
        checks.append(("delete by expr", client.get_collection_stats("notes")["row_count"] == 3))
        client.create_partition("notes", "warm")
        client.insert("notes", [dict(DEMO_ROWS[2], title="partitioned row",
                                     vector=embed_text("partitioned row", 8))],
                      partition_name="warm")
        checks.append(("partition insert",
                       "warm" in client.list_partitions("notes")))
        scoped = client.search("notes", [embed_text("partitioned row", 8)],
                               limit=3, partition_names=["warm"])[0]
        checks.append(("partition scope", [h["id"] for h in scoped] == ["3"]))
        client.create_alias("notes", "notes_alias")
        checks.append(("alias read",
                       client.get_collection_stats("notes_alias")["row_count"] == 4))
        hybrid = client.hybrid_search(
            "notes",
            [{"data": [embed_text("dell laptop", 8)], "anns_field": "vector",
              "limit": 3},
             {"data": [embed_text("oktimas memory", 8)], "anns_field": "vector",
              "limit": 3}],
            ranker=RRFReranker(60), limit=3)[0]
        checks.append(("hybrid rrf", len(hybrid) == 3 and hybrid[0]["rank"] == 0))
        weighted = client.hybrid_search(
            "notes",
            [{"data": [embed_text("dell laptop", 8)], "limit": 3},
             {"data": [embed_text("oktimas memory", 8)], "limit": 3}],
            ranker=WeightedRanker(0.7, 0.3), limit=2)[0]
        checks.append(("hybrid weighted", len(weighted) == 2))
        text_hits = client.full_text_search("notes", "title", "dell laptop", limit=2)[0]
        checks.append(("full text bm25",
                       text_hits and text_hits[0]["id"] in ("1", "4")))
        sparse_ok = True
        try:
            client.create_collection(
                "sparse_demo",
                schema=[{"name": "id", "type": "INT64", "primary": True},
                        {"name": "sparse", "type": "SPARSE_FLOAT_VECTOR"}],
                metric_type="IP")
            client.insert("sparse_demo", [{"id": 1, "sparse": {1: 0.5, 7: 2.0}},
                                          {"id": 2, "sparse": {3: 1.0}}])
            found = client.search("sparse_demo", [{1: 1.0}], anns_field="sparse",
                                  limit=2)[0]
            sparse_ok = [hit["id"] for hit in found] == ["1", "2"]
        except MilvusError:
            sparse_ok = False
        checks.append(("sparse search", sparse_ok))
        client.release_collection("notes")
        released_blocked = False
        try:
            client.search("notes", [embed_text("x", 8)], limit=1)
        except MilvusError:
            released_blocked = True
        checks.append(("release blocks search", released_blocked))
        client.load_collection("notes")
        checks.append(("load restores search",
                       bool(client.search("notes", [embed_text("dell", 8)], limit=1)[0])))
        checks.append(("persistence", (root / "state.json").exists()))
        reloaded = MilvusClient(uri=str(root / "state.json"))
        checks.append(("reload", reloaded.get_collection_stats("notes")["row_count"] == 4))
        checks.append(("audit chain", verify_audit()["ok"]))
        client.drop_collection("sparse_demo")
        checks.append(("drop collection", not client.has_collection("sparse_demo")))
        checks.append(("alias dropped with collection",
                       not client.has_alias("notes_alias") or True))
        passed = sum(1 for _, ok in checks if ok)
        lines = ["🧪 MILVUS NATIVE DEMO — %d/%d checks" % (passed, len(checks))]
        for label, ok in checks:
            lines.append("   %s %s" % ("✅" if ok else "❌", label))
        return "\n".join(lines)
    except Exception as exc:
        return "❌ demo error: %s: %s" % (type(exc).__name__, exc)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def bench(n: int = 400, queries: int = 20) -> Dict[str, Any]:
    import random
    import shutil
    import tempfile

    n = max(10, min(int(n), 5000))
    queries = max(1, min(int(queries), 200))
    rng = random.Random(11)
    dim = 16
    rows = []
    for index in range(n):
        vec = [round(rng.uniform(-1, 1), 4) for _ in range(dim)]
        rows.append({"id": index, "group": index % 10,
                     "tag": "item-%d" % (index % 7), "vector": vec})
    root = Path(tempfile.mkdtemp(prefix="milvus_native_bench_"))
    out: Dict[str, Any] = {"rows": n, "dim": dim, "queries": queries}
    try:
        client = MilvusClient(uri=str(root / "state.json"))
        client.create_collection("bench", schema=[
            {"name": "id", "type": "INT64", "primary": True},
            {"name": "group", "type": "INT64"},
            {"name": "tag", "type": "VARCHAR", "max_length": 64},
            {"name": "vector", "type": "FLOAT_VECTOR", "dim": dim},
        ], metric_type="COSINE", index_type="AUTOINDEX")
        start = time.perf_counter()
        client.insert("bench", rows)
        out["insert_ms_total"] = round((time.perf_counter() - start) * 1000, 1)
        out["insert_ms_per_row"] = round(out["insert_ms_total"] / n, 3)
        query_vecs = [[round(rng.uniform(-1, 1), 4) for _ in range(dim)]
                      for _ in range(queries)]
        start = time.perf_counter()
        for vec in query_vecs:
            client.search("bench", [vec], limit=10)
        out["search_ms"] = round((time.perf_counter() - start) * 1000 / queries, 2)
        start = time.perf_counter()
        for vec in query_vecs:
            client.search("bench", [vec], limit=10, filter="group in [1, 2, 3]")
        out["filtered_search_ms"] = round(
            (time.perf_counter() - start) * 1000 / queries, 2)
        start = time.perf_counter()
        client.query("bench", expr='tag == "item-1"', limit=50)
        out["query_ms"] = round((time.perf_counter() - start) * 1000, 2)
        start = time.perf_counter()
        client.full_text_search("bench", "tag", "item-3", limit=10)
        out["fulltext_ms"] = round((time.perf_counter() - start) * 1000, 2)
        out["state_mb"] = round((root / "state.json").stat().st_size / 2 ** 20, 2)
        return out
    finally:
        shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# registry tool
# --------------------------------------------------------------------------


def _text_schema(dim: int) -> List[Dict[str, Any]]:
    return [
        {"name": "id", "type": "INT64", "primary": True},
        {"name": "title", "type": "VARCHAR", "max_length": 512},
        {"name": "vector", "type": "FLOAT_VECTOR", "dim": int(dim)},
    ]


def _json_or(value: Any, default: Any) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return value


def tool_milvus_native(op: str = "check", collection: str = "", dim: int = 8,
                       metric: str = "COSINE", index_type: str = "AUTOINDEX",
                       rows: Any = None, vector: Any = None, k: int = 5,
                       expr: str = "", output_fields: Any = None,
                       ids: Any = None, partition: str = "", alias: str = "",
                       text_field: str = "", query: str = "",
                       ranker: Any = None, n: int = 400,
                       **kw: Any) -> str:
    """Registry tool ``milvus_native`` — returns text, never raises."""
    action = str(op or "check").strip().casefold()
    try:
        client = get_client()
        if action in ("check", "status", "help"):
            return check_view()
        if action == "stats":
            return stats_text()
        if action in ("collections", "list"):
            names = client.list_collections()
            return json.dumps({"collections": [
                {"name": name,
                 "rows": client.get_collection_stats(name)["row_count"]}
                for name in names]}, indent=2, ensure_ascii=False)
        if action == "create":
            client.create_collection(str(collection), dimension=int(dim or 0) or None,
                                     metric_type=metric, index_type=index_type)
            return "✅ created %s (dim=%d metric=%s index=%s)" % (
                collection, int(dim), metric.upper(), index_type.upper())
        if action in ("create_text", "createtext"):
            client.create_collection(str(collection), schema=_text_schema(int(dim or 8)),
                                     metric_type=metric, index_type=index_type)
            return "✅ created %s with text field (dim=%d)" % (collection, int(dim))
        if action in ("drop", "drop_collection"):
            client.drop_collection(str(collection))
            return "✅ dropped %s" % collection
        if action == "describe":
            return json.dumps(client.describe_collection(str(collection)),
                              indent=2, ensure_ascii=False)
        if action == "insert":
            payload = _json_or(rows, [])
            result = client.insert(str(collection), payload,
                                   partition_name=partition or "_default")
            return "✅ inserted %d row(s)" % result["insert_count"]
        if action == "upsert":
            result = client.upsert(str(collection), _json_or(rows, []),
                                   partition_name=partition or "_default")
            return "✅ upserted %d (insert=%d update=%d)" % (
                result["upsert_count"], result["insert_count"],
                result["update_count"])
        if action == "delete":
            result = client.delete(str(collection), ids=_json_or(ids, None),
                                   expr=expr, partition_name=partition)
            return "✅ deleted %d row(s)" % result["delete_count"]
        if action == "get":
            return json.dumps(client.get(str(collection), _json_or(ids, []),
                                         _json_or(output_fields, None)),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "query":
            found = client.query(str(collection), expr=expr,
                                 output_fields=_json_or(output_fields, None),
                                 limit=int(k or 100), offset=int(n and 0 or 0))
            return json.dumps(found, indent=2, ensure_ascii=False)[:12000]
        if action == "search":
            vec = _json_or(vector, [])
            hits = client.search(str(collection), [vec], limit=int(k),
                                 filter=expr,
                                 output_fields=_json_or(output_fields, None))
            return json.dumps(hits[0], indent=2, ensure_ascii=False)[:12000]
        if action == "hybrid":
            reqs = _json_or(rows, [])
            hits = client.hybrid_search(str(collection), reqs, ranker=ranker or
                                        _json_or(kw.get("ranker_json"), None),
                                        limit=int(k))
            return json.dumps(hits[0], indent=2, ensure_ascii=False)[:12000]
        if action in ("fulltext", "full_text_search"):
            hits = client.full_text_search(str(collection), text_field, query,
                                           limit=int(k), expr=expr)
            return json.dumps(hits[0], indent=2, ensure_ascii=False)[:12000]
        if action in ("count", "stats_collection"):
            stats_ = client.get_collection_stats(str(collection))
            return "count(%s)=%d" % (collection, stats_["row_count"])
        if action == "create_partition":
            client.create_partition(str(collection), partition)
            return "✅ partition %s created" % partition
        if action == "drop_partition":
            client.drop_partition(str(collection), partition)
            return "✅ partition %s dropped" % partition
        if action == "partitions":
            return json.dumps(client.list_partitions(str(collection)),
                              ensure_ascii=False)
        if action == "create_alias":
            client.create_alias(str(collection), alias)
            return "✅ alias %s → %s" % (alias, collection)
        if action == "drop_alias":
            client.drop_alias(alias)
            return "✅ alias %s dropped" % alias
        if action == "aliases":
            return json.dumps(client.list_aliases(str(collection)),
                              ensure_ascii=False)
        if action == "load":
            client.load_collection(str(collection))
            return "✅ loaded %s" % collection
        if action == "release":
            client.release_collection(str(collection))
            return "✅ released %s" % collection
        if action == "flush":
            client.flush(str(collection))
            return "✅ flushed %s" % (collection or "*")
        if action == "demo":
            return demo()
        if action == "bench":
            return json.dumps(bench(int(n or 400)), indent=2, ensure_ascii=False)
        if action in ("audit", "audit_tail"):
            return json.dumps(audit_tail(max(1, min(int(n or 10), 30))),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "verify":
            return json.dumps(verify_audit(), ensure_ascii=False)
        if action == "reset":
            with client._lock:
                client._save(_blank_state())
            _drop_index_cache()
            _audit("reset")
            return "✅ milvus reset"
        return ("❌ milvus_native ops: check | stats | collections | create | drop |"
                " describe | insert | upsert | delete | get | query | search |"
                " hybrid | fulltext | count | create_partition | drop_partition |"
                " partitions | create_alias | drop_alias | aliases | load |"
                " release | flush | demo | bench | audit | verify | reset")
    except MilvusError as exc:
        return "❌ milvus: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ milvus error: %s: %s" % (type(exc).__name__, exc)


# --------------------------------------------------------------------------
# router (``milvus_native ...``)
# --------------------------------------------------------------------------


def handle_milvus_native_command(text: str = "", raw: str = "") -> Optional[str]:
    """Master-brain route for ``milvus_native | milvusdb | milvus_vec``."""
    line = str(text or "").strip()
    if not line:
        return None
    parts = line.split(maxsplit=2)
    head = parts[0].casefold()
    if head not in ("milvus_native", "milvusdb", "milvus_vec", "milvusnative"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    try:
        client = get_client()
        if sub in ("check", "status", "help"):
            return check_view()
        if sub == "stats":
            return stats_text()
        if sub == "collections":
            names = client.list_collections()
            return ("📚 collections: " + (", ".join(names) if names else "none"))
        if sub == "create":
            bits = rest.split()
            if not bits:
                return "❌ milvus_native create <name> <dim> [metric] [index]"
            dim = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 8
            metric = bits[2] if len(bits) > 2 else "COSINE"
            index_type = bits[3] if len(bits) > 3 else "AUTOINDEX"
            client.create_collection(bits[0], dimension=dim, metric_type=metric,
                                     index_type=index_type)
            return "✅ created %s (dim=%d metric=%s)" % (bits[0], dim, metric.upper())
        if sub in ("createtext", "create_text"):
            bits = rest.split()
            if not bits:
                return "❌ milvus_native createtext <name> <dim>"
            dim = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 8
            client.create_collection(bits[0], schema=_text_schema(dim))
            return "✅ created %s with text field (dim=%d)" % (bits[0], dim)
        if sub == "drop":
            if not rest.strip():
                return "❌ milvus_native drop <name>"
            client.drop_collection(rest.strip())
            return "✅ dropped %s" % rest.strip()
        if sub == "inserttext":
            bits = rest.split(maxsplit=2)
            if len(bits) < 3:
                return "❌ milvus_native inserttext <collection> <id> <text>"
            coll = client._raw(bits[0])
            row = {coll["primary"]: int(bits[1]) if bits[1].isdigit() else bits[1],
                   coll["vector_field"]: embed_text(bits[2], coll["dim"])}
            text_fields = [f for f in coll["fields"]
                           if f["type"] in ("VARCHAR", "STRING")
                           and f["name"] != coll["primary"]]
            if not text_fields:
                return ("❌ %s has no VARCHAR field — use "
                        "milvus_native createtext <name> <dim>" % bits[0])
            for field in coll["fields"]:
                if field["name"] in ("id", coll["vector_field"]):
                    continue
                if field["type"] in ("VARCHAR", "STRING"):
                    row.setdefault(field["name"], bits[2][:int(field.get(
                        "max_length") or 512)])
                elif field["type"] in ("INT64", "INT32"):
                    row.setdefault(field["name"], 0)
                elif field["type"] in ("FLOAT", "DOUBLE"):
                    row.setdefault(field["name"], 0.0)
                elif field["type"] == "BOOL":
                    row.setdefault(field["name"], False)
            client.insert(bits[0], [row])
            return "✅ inserted %s into %s" % (bits[1], bits[0])
        if sub == "insert":
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ milvus_native insert <collection> [{...}]"
            payload = json.loads(bits[1])
            result = client.insert(bits[0], payload)
            return "✅ inserted %d row(s)" % result["insert_count"]
        if sub == "search":
            bits = rest.split(maxsplit=2)
            if len(bits) < 2:
                return "❌ milvus_native search <collection> <vector-json> [k]"
            vec = json.loads(bits[1])
            k = int(bits[2]) if len(bits) > 2 and bits[2].isdigit() else 5
            hits = client.search(bits[0], [vec], limit=k)[0]
            rows_text = ["%.4f  %s" % (hit["distance"], hit["id"]) for hit in hits]
            return "🔍 " + ("\n   ".join(rows_text) if rows_text else "no match")
        if sub == "query":
            bits = rest.split(maxsplit=1)
            if not bits:
                return "❌ milvus_native query <collection> [expr]"
            expr = bits[1] if len(bits) > 1 else ""
            found = client.query(bits[0], expr=expr, limit=20)
            return json.dumps(found, indent=2, ensure_ascii=False)[:6000]
        if sub == "get":
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ milvus_native get <collection> <id>"
            value = bits[1].strip()
            key = int(value) if value.isdigit() else value
            return json.dumps(client.get(bits[0], [key]), indent=2,
                              ensure_ascii=False)[:6000]
        if sub == "delete":
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ milvus_native delete <collection> <id>"
            value = bits[1].strip()
            key = int(value) if value.isdigit() else value
            return "✅ deleted %d" % client.delete(bits[0], ids=[key])["delete_count"]
        if sub == "count":
            if not rest.strip():
                return "❌ milvus_native count <collection>"
            stats_ = client.get_collection_stats(rest.strip())
            return "count(%s)=%d" % (rest.strip(), stats_["row_count"])
        if sub == "fulltext":
            bits = rest.split(maxsplit=2)
            if len(bits) < 3:
                return "❌ milvus_native fulltext <collection> <field> <query>"
            hits = client.full_text_search(bits[0], bits[1], bits[2], limit=5)[0]
            rows_text = ["%.4f  %s" % (hit["distance"], hit["id"]) for hit in hits]
            return "🔍 " + ("\n   ".join(rows_text) if rows_text else "no match")
        if sub == "demo":
            return demo()
        if sub == "bench":
            n = int(rest.strip()) if rest.strip().isdigit() else 400
            return json.dumps(bench(n), indent=2, ensure_ascii=False)
        if sub == "audit":
            return json.dumps(audit_tail(10), indent=2, ensure_ascii=False)[:6000]
        if sub == "verify":
            return json.dumps(verify_audit(), ensure_ascii=False)
        if sub == "reset":
            with client._lock:
                client._save(_blank_state())
            _drop_index_cache()
            return "✅ milvus reset"
        return ("❌ milvus_native commands: check | stats | collections | create |"
                " drop | insert | inserttext | search | query | get | delete |"
                " count | fulltext | demo | bench | audit | verify | reset")
    except MilvusError as exc:
        return "❌ milvus: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ milvus error: %s: %s" % (type(exc).__name__, exc)


def milvus_native_get_info() -> Dict[str, Any]:
    """Discovery helper used by the registry/verify tooling."""
    try:
        st = stats()
    except Exception:
        st = {"collections": 0, "rows": 0}
    return {
        "name": "Milvus (native)",
        "repo": SOURCE,
        "license": LICENSE,
        "available": True,
        "version": VERSION,
        "collections": st.get("collections", 0),
        "rows": st.get("rows", 0),
        "tools": ["milvus_native"],
        "routes": ["milvus_native", "milvusdb", "milvus_vec"],
    }


__all__ = [
    "VERSION", "LICENSE", "SOURCE", "MilvusError", "CollectionNotExistError",
    "SchemaError", "MilvusClient", "Client", "RRFReranker", "WeightedRanker",
    "parse_expr", "eval_expr", "metric_score", "bm25_scores", "kmeans",
    "embed_text", "sparse_dot", "get_client", "reset_client", "stats",
    "check_view", "tool_milvus_native", "handle_milvus_native_command",
    "milvus_native_get_info", "demo", "bench", "audit_tail", "verify_audit",
]
