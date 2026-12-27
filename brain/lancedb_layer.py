"""LanceDB Layer — brain/lancedb_layer.py

Feature adopted: lancedb/lancedb (**Apache-2.0**, LICENSE verbatim + ORIGIN.md
in `external/lancedb/`). Gap-check: #30 FAISS ANN index deta hai, #33 GraphRAG
graph deta hai, par **embedded columnar database** missing thi — koi
schema-aware row store, versioning/time-travel, scalar index, prefiltered
vector search, BM25 full-text search ya hybrid (RRF) retrieval nahi tha.

Native house port (stdlib-only, offline, deterministic seed):

  * Schema / Field   — str | int | float | bool | vector(dim) columnar rows
  * LanceTable       — add, merge_insert (upsert/skip), delete, update,
                       count_rows, to_rows, projection, fragments + compact
  * Versioning       — har mutation naya version; checkout() read-only view;
                       restore() naya version (Lance time-travel parity)
  * ScalarIndex      — equality bitmap + sorted range table (bisect)
  * VectorIndex      — `flat` (exact), `ivf_flat` (nprobe lists),
                       `ivf_pq` (residual product quantization + ADC table),
                       prefilter (where pehle) / postfilter, refine_factor
  * FTSIndex         — tantivy-style inverted index + BM25 (k1, b)
  * Rerankers        — RRFReranker (k=60) + LinearCombinationReranker
  * LanceDB          — named tables, JSON persistence w/ atomic replace
  * hash-chained redacted audit (row payloads kabhi log nahi hotay)

Honest parity notes (docs/lancedb_layer.md mein detail):
  * Upstream Rust + Lance columnar format + object storage; yahan Python
    column-major dicts + ek JSON manifest/database file hai.
  * IVF_PQ residual quantization upstream jaisa hai (centroid ke against
    residual, ADC table), par OPQ rotation / 4-bit SIMD kernels nahi.
  * Versioning MVCC snapshots hain, copy-on-write files nahi; history cap
    `MAX_VERSIONS` versions.
  * FTS: BM25 ranking + `%`/`_` LIKE; phrase queries, stemming, tantivy token
    positions (proximity) out of scope.
  * Koi native extension, koi network call, koi cloud credentials nahi.
"""
from __future__ import annotations

import bisect
import hashlib
import json
import math
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

try:                                        # package import
    from brain.faiss_layer import (ProductQuantizer, dot, kmeans, l2sq, norm)
except Exception:                           # pragma: no cover - direct run
    from faiss_layer import (ProductQuantizer, dot, kmeans, l2sq, norm)

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/lancedb/lancedb"
LICENSE = "Apache-2.0"
SEED = 1337

FIELD_TYPES = ("str", "int", "float", "bool", "vector")
INDEX_KINDS = ("flat", "ivf_flat", "ivf_pq")
METRICS = ("l2", "cosine", "dot")

MAX_ROWS = 200_000
MAX_DIM = 4096
MAX_K = 1000
MAX_VERSIONS = 64
PERSIST_HISTORY = 8

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "lancedb_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "lancedb_audit.jsonl"

_USAGE = (
    "lancedb: check | tables | create <table> | drop <table> | "
    "add <table> <json-row|json-array> | upsert <table> <key> <json> | "
    "delete <table> <where> | update <table> <where> <json> | "
    "rows <table> [where] | count <table> [where] | "
    "search <table> <column> <vector> [k] | fts <table> <column> <query> [k] | "
    "hybrid <table> <vector-col> <text-col> [k] | index <table> <column> | "
    "versions <table> | checkout <table> <version> | restore <table> <version> | "
    "compact <table> | stats | demo | bench | audit [n] | verify | reset"
)


# ------------------------------------------------------------------ plumbing
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_LANCEDB_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_LANCEDB_AUDIT")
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
    """Append-only hash chain. Row payloads NEVER logged (counts/flags only)."""
    with _AUDIT_LOCK:                       # read+write one critical section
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
def as_vector(value: Any) -> List[float]:
    """list/tuple/JSON string/'1,2,3' -> list[float]."""
    if isinstance(value, (list, tuple)):
        raw = list(value)
    elif isinstance(value, str):
        txt = value.strip()
        if not txt:
            return []
        raw = json.loads(txt) if txt.startswith("[") else [
            p for p in txt.replace(";", ",").split(",") if p.strip()]
    else:
        return []
    out: List[float] = []
    for x in raw:
        try:
            f = float(x)
        except (TypeError, ValueError):
            raise ValueError(f"not a number: {x!r}")
        if not math.isfinite(f):
            raise ValueError("non-finite value")
        out.append(f)
    return out


def normalize(a: Sequence[float]) -> List[float]:
    n = norm(a)
    if n <= 0.0:
        return [0.0 for _ in a]
    return [x / n for x in a]


def _dist(metric: str, q: Sequence[float], v: Sequence[float]) -> float:
    """Ascending distance: l2 = squared euclid, cosine = 1 - cos, dot = -dot."""
    if metric == "l2":
        return l2sq(q, v)
    if metric == "cosine":
        return 1.0 - dot(q, v)
    return -dot(q, v)


def _sub(a: Sequence[float], b: Sequence[float]) -> List[float]:
    return [x - y for x, y in zip(a, b)]


# ------------------------------------------------------------------- schema
class Field:
    __slots__ = ("name", "type", "dim")

    def __init__(self, name: str, type: str = "str", dim: int = 0):
        self.name = str(name)
        t = str(type or "str").lower()
        if t not in FIELD_TYPES:
            raise ValueError(f"field type must be one of {FIELD_TYPES}")
        self.type = t
        self.dim = int(dim or 0)
        if t == "vector":
            if self.dim < 1 or self.dim > MAX_DIM:
                raise ValueError(f"vector dim out of range (1..{MAX_DIM})")

    def coerce(self, value: Any) -> Any:
        if value is None:
            return None
        if self.type == "str":
            if not isinstance(value, str):
                raise ValueError(f"{self.name}: expected str")
            return value
        if self.type == "bool":
            if not isinstance(value, bool):
                raise ValueError(f"{self.name}: expected bool")
            return value
        if self.type == "int":
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{self.name}: expected int")
            return value
        if self.type == "float":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{self.name}: expected number")
            f = float(value)
            if not math.isfinite(f):
                raise ValueError(f"{self.name}: non-finite")
            return f
        vec = as_vector(value)
        if len(vec) != self.dim:
            raise ValueError(f"{self.name}: vector dim {len(vec)} != {self.dim}")
        return vec

    def to_dict(self) -> Dict[str, Any]:
        return {"name": self.name, "type": self.type, "dim": self.dim}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Field":
        return cls(str(data.get("name", "")), str(data.get("type", "str")),
                   int(data.get("dim", 0)))


class Schema:
    """Ordered column definitions; row validation + coercion."""

    def __init__(self, fields: Optional[Iterable[Field]] = None):
        self.fields: List[Field] = list(fields or [])

    # ---- construction
    @classmethod
    def from_dicts(cls, rows: Sequence[Dict[str, Any]]) -> "Schema":
        names: List[str] = []
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("rows must be JSON objects")
            for key in row:
                if key not in names:
                    names.append(str(key))
        fields: List[Field] = []
        for name in names:
            values = [r.get(name) for r in rows if r.get(name) is not None]
            fields.append(_infer_field(name, values))
        return cls(fields)

    # ---- access
    def __len__(self) -> int:
        return len(self.fields)

    def names(self) -> List[str]:
        return [f.name for f in self.fields]

    def get(self, name: str) -> Optional[Field]:
        for f in self.fields:
            if f.name == name:
                return f
        return None

    def require(self, name: str) -> Field:
        f = self.get(name)
        if f is None:
            raise ValueError(f"unknown column: {name}")
        return f

    def add(self, field: Field) -> "Schema":
        if self.get(field.name):
            raise ValueError(f"duplicate column: {field.name}")
        self.fields.append(field)
        return self

    def vector_columns(self) -> List[str]:
        return [f.name for f in self.fields if f.type == "vector"]

    def validate(self, rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        known = set(self.names())
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("rows must be JSON objects")
            extra = set(row) - known
            if extra:
                raise ValueError(f"unknown columns: {sorted(extra)}")
            clean: Dict[str, Any] = {}
            for f in self.fields:
                clean[f.name] = f.coerce(row.get(f.name))
            out.append(clean)
        return out

    def to_dict(self) -> Dict[str, Any]:
        return {"fields": [f.to_dict() for f in self.fields]}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Schema":
        return cls([Field.from_dict(f) for f in (data.get("fields") or [])])


def _infer_field(name: str, values: Sequence[Any]) -> Field:
    if not values:
        return Field(name, "str")
    if all(isinstance(v, bool) for v in values):
        return Field(name, "bool")
    if all(isinstance(v, int) and not isinstance(v, bool) for v in values):
        return Field(name, "int")
    if all(isinstance(v, (int, float)) and not isinstance(v, bool)
           for v in values):
        return Field(name, "float")
    if all(isinstance(v, str) for v in values):
        return Field(name, "str")
    if all(isinstance(v, (list, tuple)) for v in values):
        dims = {len(v) for v in values}
        if len(dims) == 1:
            return Field(name, "vector", dims.pop())
        raise ValueError(f"{name}: inconsistent vector dims {sorted(dims)}")
    raise ValueError(f"{name}: mixed value types cannot be inferred")


# --------------------------------------------------------------- where clause
_TOKEN_RE = re.compile(r"""
    \s*
    (?:(?P<num>-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)
      |(?P<str>'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")
      |(?P<op><=|>=|<>|!=|==|=|<|>)
      |(?P<ident>[A-Za-z_][A-Za-z0-9_.]*)
      |(?P<punct>[(),])
    )
""", re.VERBOSE)

_KEYWORDS = {"AND", "OR", "NOT", "IN", "LIKE", "IS", "NULL", "TRUE", "FALSE"}


def _tokenize(text: str) -> List[Tuple[str, Any]]:
    tokens: List[Tuple[str, Any]] = []
    pos = 0
    raw = str(text or "")
    while pos < len(raw):
        if raw[pos:].strip() == "":
            break
        m = _TOKEN_RE.match(raw, pos)
        if not m:
            raise ValueError(f"where: cannot parse at {raw[pos:pos + 24]!r}")
        pos = m.end()
        if m.group("num") is not None:
            txt = m.group("num")
            tokens.append(("num", float(txt) if any(c in txt for c in ".eE")
                           else int(txt)))
        elif m.group("str") is not None:
            body = m.group("str")[1:-1]
            tokens.append(("str", body.replace("\\'", "'")
                           .replace('\\"', '"')))
        elif m.group("op") is not None:
            tokens.append(("op", m.group("op")))
        elif m.group("ident") is not None:
            word = m.group("ident")
            tokens.append(("kw", word.upper()) if word.upper() in _KEYWORDS
                          else ("ident", word))
        else:
            tokens.append(("punct", m.group("punct")))
    return tokens


class Where:
    """Compiled where-expression: callable(row) -> bool + metadata."""

    def __init__(self, expr: str, fn: Callable[[Dict[str, Any]], bool],
                 columns: Sequence[str], simple_eq: Optional[Tuple[str, Any]]):
        self.expr = expr
        self.fn = fn
        self.columns = list(columns)
        self.simple_eq = simple_eq

    def __call__(self, row: Dict[str, Any]) -> bool:
        return bool(self.fn(row))

    def __repr__(self) -> str:              # pragma: no cover - debug helper
        return f"Where({self.expr!r})"


class _Parser:
    def __init__(self, tokens: List[Tuple[str, Any]], columns: Sequence[str]):
        self.tokens = tokens
        self.pos = 0
        self.columns = set(columns)
        self.used: List[str] = []
        self.boolean = False
        self.simple_eq: Optional[Tuple[str, Any]] = None

    # ---- helpers
    def peek(self) -> Tuple[str, Any]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) \
            else ("eof", None)

    def take(self) -> Tuple[str, Any]:
        tok = self.peek()
        self.pos += 1
        return tok

    def accept(self, kind: str, value: Any = None) -> bool:
        k, v = self.peek()
        if k == kind and (value is None or v == value):
            self.pos += 1
            return True
        return False

    def expect(self, kind: str, value: Any = None) -> Tuple[str, Any]:
        tok = self.take()
        if tok[0] != kind or (value is not None and tok[1] != value):
            raise ValueError(f"where: expected {value or kind}, got {tok[1]!r}")
        return tok

    # ---- grammar
    def parse(self) -> Callable[[Dict[str, Any]], bool]:
        if not self.tokens:
            raise ValueError("where: empty expression")
        fn = self.or_expr()
        if self.peek()[0] != "eof":
            raise ValueError(f"where: unexpected {self.peek()[1]!r}")
        if self.boolean:            # only a lone comparison is index-narrowable
            self.simple_eq = None
        return fn

    def or_expr(self) -> Callable[[Dict[str, Any]], bool]:
        parts = [self.and_expr()]
        while self.accept("kw", "OR"):
            parts.append(self.and_expr())
        if len(parts) == 1:
            return parts[0]
        self.boolean = True
        return lambda row: any(p(row) for p in parts)

    def and_expr(self) -> Callable[[Dict[str, Any]], bool]:
        parts = [self.not_expr()]
        while self.accept("kw", "AND"):
            parts.append(self.not_expr())
        if len(parts) == 1:
            return parts[0]
        self.boolean = True
        return lambda row: all(p(row) for p in parts)

    def not_expr(self) -> Callable[[Dict[str, Any]], bool]:
        if self.accept("kw", "NOT"):
            self.boolean = True
            inner = self.not_expr()
            return lambda row: not inner(row)
        return self.primary()

    def primary(self) -> Callable[[Dict[str, Any]], bool]:
        if self.accept("punct", "("):
            self.boolean = True
            inner = self.or_expr()
            self.expect("punct", ")")
            return inner
        return self.comparison()

    def comparison(self) -> Callable[[Dict[str, Any]], bool]:
        kind, name = self.take()
        if kind != "ident":
            raise ValueError(f"where: expected column, got {name!r}")
        col = str(name)
        if col not in self.columns:
            raise ValueError(f"where: unknown column {col}")
        if col not in self.used:
            self.used.append(col)

        if self.accept("kw", "IS"):
            negate = self.accept("kw", "NOT")
            self.expect("kw", "NULL")
            if negate:
                return lambda row: row.get(col) is not None
            return lambda row: row.get(col) is None

        negate = self.accept("kw", "NOT")

        if self.accept("kw", "IN"):
            self.expect("punct", "(")
            values: List[Any] = []
            while True:
                v = self.value()
                values.append(v)
                if not self.accept("punct", ","):
                    break
            self.expect("punct", ")")
            wanted = tuple(values)

            def in_fn(row: Dict[str, Any]) -> bool:
                got = row.get(col)
                ok = got is not None and got in wanted
                return (not ok) if negate else ok
            return in_fn

        if self.accept("kw", "LIKE"):
            pattern = self.expect("str")[1]
            rx = re.compile("^" + re.escape(str(pattern)).replace("%", ".*")
                            .replace("_", ".") + "$", re.IGNORECASE)

            def like_fn(row: Dict[str, Any]) -> bool:
                got = row.get(col)
                ok = isinstance(got, str) and bool(rx.match(got))
                return (not ok) if negate else ok
            return like_fn

        if negate:
            raise ValueError("where: NOT only supports IN / LIKE / NULL")

        op = self.expect("op")[1]
        value = self.value()
        cmp_fn = _comparator(op)
        if op == "=" and not isinstance(value, (list, tuple)):
            self.simple_eq = (col, value)

        def cmp_row(row: Dict[str, Any]) -> bool:
            got = row.get(col)
            if got is None:
                return False
            return cmp_fn(got, value)
        return cmp_row

    def value(self) -> Any:
        kind, val = self.take()
        if kind in ("num", "str"):
            return val
        if kind == "kw" and val == "NULL":
            return None
        if kind == "kw" and val in ("TRUE", "FALSE"):
            return val == "TRUE"
        raise ValueError(f"where: expected value, got {val!r}")


def _comparator(op: str) -> Callable[[Any, Any], bool]:
    if op in ("=", "=="):
        return lambda a, b: a == b
    if op in ("!=", "<>"):
        return lambda a, b: a != b
    if op == ">":
        return lambda a, b: a > b
    if op == ">=":
        return lambda a, b: a >= b
    if op == "<":
        return lambda a, b: a < b
    if op == "<=":
        return lambda a, b: a <= b
    raise ValueError(f"where: unknown operator {op}")


def parse_where(expr: Any, columns: Sequence[str]) -> Optional[Where]:
    txt = str(expr or "").strip()
    if not txt:
        return None
    parser = _Parser(_tokenize(txt), columns)
    fn = parser.parse()
    return Where(txt, fn, parser.used, parser.simple_eq)


# ------------------------------------------------------------- scalar index
class ScalarIndex:
    """Bitmap (equality) + sorted table (range) for one scalar column."""

    def __init__(self, column: str):
        self.column = column
        self.eq_map: Dict[Any, List[int]] = {}
        self.sorted: List[Tuple[Any, int]] = []
        self.built_rows = 0

    def build(self, values: Sequence[Any]) -> "ScalarIndex":
        eq: Dict[Any, List[int]] = {}
        rows: List[Tuple[Any, int]] = []
        for i, v in enumerate(values):
            if v is None:
                continue
            eq.setdefault(v, []).append(i)
            rows.append((v, i))
        rows.sort(key=lambda r: (r[0], r[1]))
        self.eq_map = eq
        self.sorted = rows
        self.built_rows = len(values)
        return self

    # ---- lookups
    def eq(self, value: Any) -> List[int]:
        return list(self.eq_map.get(value, []))

    def range(self, op: str, value: Any) -> List[int]:
        keys = [r[0] for r in self.sorted]
        if op == ">":
            start = bisect.bisect_right(keys, value)
            return [r[1] for r in self.sorted[start:]]
        if op == ">=":
            start = bisect.bisect_left(keys, value)
            return [r[1] for r in self.sorted[start:]]
        if op == "<":
            end = bisect.bisect_left(keys, value)
            return [r[1] for r in self.sorted[:end]]
        if op == "<=":
            end = bisect.bisect_right(keys, value)
            return [r[1] for r in self.sorted[:end]]
        raise ValueError(f"scalar index: unsupported range op {op}")

    def stats(self) -> Dict[str, Any]:
        return {"column": self.column, "distinct": len(self.eq_map),
                "rows": self.built_rows}


# ------------------------------------------------------------------- FTS
_TERM_RE = re.compile(r"[^\W_]+", re.UNICODE)


def tokenize(text: Any) -> List[str]:
    return _TERM_RE.findall(str(text or "").lower())


class FTSIndex:
    """Inverted index + BM25 (k1=1.2, b=0.75) full-text ranking."""

    def __init__(self, column: str, k1: float = 1.2, b: float = 0.75):
        self.column = column
        self.k1 = float(k1)
        self.b = float(b)
        self.postings: Dict[str, List[Tuple[int, int]]] = {}
        self.doc_len: List[int] = []
        self.avgdl = 0.0
        self.n_docs = 0

    def build(self, texts: Sequence[Any]) -> "FTSIndex":
        postings: Dict[str, List[Tuple[int, int]]] = {}
        lens: List[int] = []
        for pos, text in enumerate(texts):
            terms = tokenize(text)
            lens.append(len(terms))
            counts: Dict[str, int] = {}
            for t in terms:
                counts[t] = counts.get(t, 0) + 1
            for term, tf in counts.items():
                postings.setdefault(term, []).append((pos, tf))
        self.postings = postings
        self.doc_len = lens
        self.n_docs = len(lens)
        self.avgdl = (sum(lens) / self.n_docs) if self.n_docs else 0.0
        return self

    def idf(self, term: str) -> float:
        df = len(self.postings.get(term, ()))
        if df == 0:
            return 0.0
        return math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))

    def search(self, query: Any, k: int = 10,
               allowed: Optional[Iterable[int]] = None
               ) -> List[Tuple[int, float]]:
        terms = [t for t in tokenize(query) if t in self.postings]
        if not terms or not self.n_docs:
            return []
        allow = set(allowed) if allowed is not None else None
        scores: Dict[int, float] = {}
        for term in terms:
            idf = self.idf(term)
            for pos, tf in self.postings[term]:
                if allow is not None and pos not in allow:
                    continue
                dl = self.doc_len[pos] or 1
                denom = tf + self.k1 * (1.0 - self.b
                                        + self.b * dl / max(1e-9, self.avgdl))
                scores[pos] = scores.get(pos, 0.0) + idf * tf * (self.k1 + 1) \
                    / max(1e-9, denom)
        rows = sorted(scores.items(), key=lambda r: (-r[1], r[0]))
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def stats(self) -> Dict[str, Any]:
        return {"column": self.column, "terms": len(self.postings),
                "docs": self.n_docs, "avg_len": round(self.avgdl, 3)}


# ------------------------------------------------------------- vector index
class VectorIndex:
    """IVF-style vector index with exact / IVF_FLAT / IVF_PQ flavours."""

    def __init__(self, column: str, dim: int, metric: str = "l2",
                 kind: str = "ivf_flat", num_partitions: int = 8,
                 num_sub_vectors: int = 4, nbits: int = 4, nprobes: int = 4,
                 refine_factor: int = 1, seed: int = SEED):
        if metric not in METRICS:
            raise ValueError(f"metric must be one of {METRICS}")
        if kind not in INDEX_KINDS:
            raise ValueError(f"index kind must be one of {INDEX_KINDS}")
        self.column = column
        self.dim = int(dim)
        self.metric = metric
        self.kind = kind
        self.num_partitions = max(1, int(num_partitions))
        self.num_sub_vectors = max(1, int(num_sub_vectors))
        self.nbits = max(1, min(int(nbits), 8))
        self.nprobes = max(1, int(nprobes))
        self.refine_factor = max(1, int(refine_factor))
        self.seed = int(seed)

        self.positions: List[int] = []
        self.local_of: Dict[int, int] = {}
        self.vectors: List[List[float]] = []
        self.centroids: List[List[float]] = []
        self.lists: List[List[int]] = []
        self.assign: List[int] = []
        self.pq: Optional[ProductQuantizer] = None
        self.codes: List[List[int]] = []
        self.m = 0

    # ---- build
    def build(self, positions: Sequence[int],
              vectors: Sequence[Sequence[float]]) -> "VectorIndex":
        self.positions = [int(p) for p in positions]
        self.local_of = {p: i for i, p in enumerate(self.positions)}
        self.assign, self.lists, self.codes = [], [], []
        self.centroids, self.pq, self.m = [], None, 0
        raw = [as_vector(v) for v in vectors]
        for v in raw:
            if len(v) != self.dim:
                raise ValueError(f"vector dim {len(v)} != index dim {self.dim}")
        self.vectors = [normalize(v) if self.metric == "cosine" else list(v)
                        for v in raw]
        if not self.vectors or self.kind == "flat":
            return self

        centers, assign = kmeans(self.vectors,
                                 min(self.num_partitions, len(self.vectors)),
                                 seed=self.seed)
        self.centroids = centers
        self.assign = list(assign)
        self.lists = [[] for _ in centers]
        for local, cid in enumerate(self.assign):
            self.lists[cid].append(local)
        if self.kind == "ivf_pq":
            residuals = [_sub(self.vectors[i], self.centroids[self.assign[i]])
                         for i in range(len(self.vectors))]
            self.pq = ProductQuantizer(self.dim, self.num_sub_vectors,
                                       self.nbits, self.seed)
            self.pq.train(residuals)
            self.m = self.pq.m
            self.codes = [self.pq.encode(r) for r in residuals]
        return self

    # ---- search
    def _probe(self, query: Sequence[float],
               nprobes: Optional[int] = None) -> List[int]:
        if not self.centroids:
            return []
        n = max(1, min(int(nprobes or self.nprobes), len(self.centroids)))
        order = sorted(range(len(self.centroids)),
                       key=lambda c: (l2sq(query, self.centroids[c]), c))
        return order[:n]

    def _candidate_distance(self, query: Sequence[float], cid: int,
                            local: int) -> float:
        if self.kind == "ivf_pq" and self.pq is not None:
            residual_q = _sub(query, self.centroids[cid])
            table = self.pq.adc_table(residual_q)
            total = 0.0
            for sub, code in enumerate(self.codes[local]):
                total += table[sub][code]
            return total / 2.0 if self.metric == "cosine" else total
        return _dist(self.metric, query, self.vectors[local])

    def search(self, query: Sequence[float], k: int = 10,
               allowed: Optional[Iterable[int]] = None,
               nprobes: Optional[int] = None,
               refine_factor: Optional[int] = None
               ) -> List[Tuple[int, float]]:
        q = as_vector(query)
        if len(q) != self.dim:
            raise ValueError(f"query dim {len(q)} != index dim {self.dim}")
        if self.metric == "cosine":
            q = normalize(q)
        if not self.vectors:
            return []
        k = max(1, min(int(k or 1), MAX_K))
        if self.kind == "flat" or not self.centroids:
            cand = [(pos, _dist(self.metric, q, vec))
                    for pos, vec in zip(self.positions, self.vectors)]
        else:
            cand = []
            for cid in self._probe(q, nprobes):
                for local in self.lists[cid]:
                    cand.append((self.positions[local],
                                 self._candidate_distance(q, cid, local)))
        allow = set(int(a) for a in allowed) if allowed is not None else None
        if allow is not None:
            cand = [c for c in cand if c[0] in allow]
        cand.sort(key=lambda r: (r[1], r[0]))
        rf = max(1, int(refine_factor or self.refine_factor))
        if rf > 1 and self.kind != "flat":
            head = cand[: max(k, k * rf)]
            cand = [(pos, _dist(self.metric, q, self.vectors[self.local_of[pos]]))
                    for pos, _ in head]
            cand.sort(key=lambda r: (r[1], r[0]))
        return cand[:k]

    def stats(self) -> Dict[str, Any]:
        return {"column": self.column, "kind": self.kind,
                "metric": self.metric, "dim": self.dim,
                "indexed": len(self.positions),
                "partitions": len(self.centroids),
                "num_sub_vectors": self.m or self.num_sub_vectors,
                "nbits": self.nbits, "nprobes": self.nprobes,
                "refine_factor": self.refine_factor}

    # ---- persistence config only (indexes rebuild lazily)
    def config(self) -> Dict[str, Any]:
        return {"column": self.column, "dim": self.dim,
                "metric": self.metric, "kind": self.kind,
                "num_partitions": self.num_partitions,
                "num_sub_vectors": self.num_sub_vectors,
                "nbits": self.nbits, "nprobes": self.nprobes,
                "refine_factor": self.refine_factor, "seed": self.seed}

    @classmethod
    def from_config(cls, data: Dict[str, Any]) -> "VectorIndex":
        return cls(str(data.get("column", "")), int(data.get("dim", 0)),
                   str(data.get("metric", "l2")), str(data.get("kind", "ivf_flat")),
                   int(data.get("num_partitions", 8)),
                   int(data.get("num_sub_vectors", 4)),
                   int(data.get("nbits", 4)), int(data.get("nprobes", 4)),
                   int(data.get("refine_factor", 1)), int(data.get("seed", SEED)))


# ---------------------------------------------------------------- rerankers
def _minmax(values: Sequence[float]) -> List[float]:
    if not values:
        return []
    lo, hi = min(values), max(values)
    if hi - lo <= 1e-12:
        return [1.0 for _ in values]
    return [(v - lo) / (hi - lo) for v in values]


class RRFReranker:
    """Reciprocal Rank Fusion: score = Σ 1/(k + rank)."""

    name = "rrf"

    def __init__(self, k: int = 60):
        self.k = max(1, int(k))

    def rerank(self, vector_rows: Sequence[Dict[str, Any]],
               text_rows: Sequence[Dict[str, Any]],
               k: int = 10) -> List[Dict[str, Any]]:
        scores: Dict[int, float] = {}
        rows: Dict[int, Dict[str, Any]] = {}
        for source in (vector_rows, text_rows):
            for rank, row in enumerate(source):
                rid = int(row.get("_rowid", rank))
                rows.setdefault(rid, row)
                scores[rid] = scores.get(rid, 0.0) + 1.0 / (self.k + rank + 1)
        ordered = sorted(scores.items(), key=lambda r: (-r[1], r[0]))
        out = []
        for rid, score in ordered[:max(1, int(k))]:
            merged = dict(rows[rid])
            merged["_relevance_score"] = round(score, 6)
            merged["_reranker"] = self.name
            out.append(merged)
        return out


class LinearCombinationReranker:
    """Normalized score blend: w * vector + (1 - w) * text."""

    name = "linear"

    def __init__(self, weight: float = 0.7, fill: float = 1.0):
        self.weight = min(1.0, max(0.0, float(weight)))
        self.fill = float(fill)

    def rerank(self, vector_rows: Sequence[Dict[str, Any]],
               text_rows: Sequence[Dict[str, Any]],
               k: int = 10) -> List[Dict[str, Any]]:
        vscore = {int(r.get("_rowid", i)):
                  float(r.get("_distance", 0.0))
                  for i, r in enumerate(vector_rows)}
        tscore = {int(r.get("_rowid", i)): float(r.get("_score", 0.0))
                  for i, r in enumerate(text_rows)}
        vnorm, tnorm = {}, {}
        vkeys = list(vscore)
        tkeys = list(tscore)
        for key, val in zip(vkeys, _minmax([vscore[k] for k in vkeys])):
            vnorm[key] = 1.0 - val              # lower distance => higher
        for key, val in zip(tkeys, _minmax([tscore[k] for k in tkeys])):
            tnorm[key] = val
        rows: Dict[int, Dict[str, Any]] = {}
        for row in list(vector_rows) + list(text_rows):
            rows.setdefault(int(row.get("_rowid", 0)), row)
        combined = {}
        for rid in set(vnorm) | set(tnorm):
            combined[rid] = (self.weight * vnorm.get(rid, 0.0)
                             + (1.0 - self.weight) * tnorm.get(rid, 0.0))
        ordered = sorted(combined.items(), key=lambda r: (-r[1], r[0]))
        out = []
        for rid, score in ordered[:max(1, int(k))]:
            merged = dict(rows[rid])
            merged["_relevance_score"] = round(score, 6)
            merged["_reranker"] = self.name
            out.append(merged)
        return out


# ------------------------------------------------------------------- table
class LanceTable:
    """Schema-aware columnar table with versions, indexes and search."""

    def __init__(self, name: str, schema: Optional[Schema] = None,
                 readonly: bool = False):
        self.name = str(name)
        self.schema = schema or Schema()
        self.columns: Dict[str, List[Any]] = {f.name: [] for f in self.schema.fields}
        self.fragments: List[int] = []
        self.version = 0
        self.manifest: List[Dict[str, Any]] = []
        self.history: Dict[int, Dict[str, List[Any]]] = {}
        self.readonly = bool(readonly)
        self.checked_out_at: Optional[int] = None
        self._scalar: Dict[str, ScalarIndex] = {}
        self._fts: Dict[str, FTSIndex] = {}
        self._vector: Dict[str, VectorIndex] = {}
        self._vector_cfg: Dict[str, Dict[str, Any]] = {}
        self._fts_cfg: Dict[str, float] = {}

    # ---- basics
    def __len__(self) -> int:
        return len(next(iter(self.columns.values()))) if self.columns else 0

    @property
    def nrows(self) -> int:
        return len(self)

    def column(self, name: str) -> List[Any]:
        if name not in self.columns:
            raise ValueError(f"unknown column: {name}")
        return self.columns[name]

    def row(self, pos: int) -> Dict[str, Any]:
        return {f.name: self.columns[f.name][pos] for f in self.schema.fields}

    def _guard_write(self) -> None:
        if self.readonly:
            raise ValueError(
                f"table '{self.name}' is a read-only checkout of version "
                f"{self.checked_out_at}; use restore() on the live table")

    # ---- versions
    def _commit(self, op: str, changed: int) -> int:
        self.version += 1
        self.history[self.version] = {
            name: list(values) for name, values in self.columns.items()}
        self.manifest.append({"version": self.version, "ts": _now(),
                              "op": op, "rows": self.nrows,
                              "changed": int(changed),
                              "fragments": len(self.fragments)})
        for old in sorted(self.history)[:-MAX_VERSIONS]:
            self.history.pop(old, None)
        self._scalar.clear()
        self._fts.clear()
        self._vector.clear()
        return self.version

    def versions(self) -> List[Dict[str, Any]]:
        return [dict(m) for m in self.manifest]

    def checkout(self, version: int) -> "LanceTable":
        v = int(version)
        if v not in self.history:
            raise ValueError(f"version {v} not retained (available: "
                             f"{sorted(self.history)[:3]}...)")
        snap = LanceTable(f"{self.name}@v{v}", self.schema, readonly=True)
        snap.columns = {k: list(val) for k, val in self.history[v].items()}
        snap.version = v
        snap.checked_out_at = v
        snap.manifest = [dict(m) for m in self.manifest if m["version"] <= v]
        snap.fragments = list(self.fragments)
        return snap

    def restore(self, version: int) -> int:
        self._guard_write()
        v = int(version)
        if v not in self.history:
            raise ValueError(f"version {v} not retained")
        self.columns = {k: list(val) for k, val in self.history[v].items()}
        self.fragments = [self.nrows] if self.nrows else []
        audit("restore", table=self.name, version=v)
        return self._commit("restore", self.nrows)

    # ---- writes
    def add(self, rows: Sequence[Dict[str, Any]]) -> int:
        self._guard_write()
        clean = self.schema.validate(rows)
        if not clean:
            return self.version
        if self.nrows + len(clean) > MAX_ROWS:
            raise ValueError(f"row cap exceeded ({MAX_ROWS})")
        for f in self.schema.fields:
            self.columns.setdefault(f.name, []).extend(r[f.name] for r in clean)
        self.fragments.append(len(clean))
        audit("add", table=self.name, rows=len(clean))
        return self._commit("add", len(clean))

    def merge_insert(self, rows: Sequence[Dict[str, Any]], on: str,
                     when_matched: str = "update") -> Dict[str, int]:
        """Upsert on `on` (unique key column): update | skip."""
        self._guard_write()
        key = self.schema.require(on)
        policy = str(when_matched or "update").lower()
        if policy not in ("update", "skip"):
            raise ValueError("when_matched must be 'update' or 'skip'")
        clean = self.schema.validate(rows)
        index: Dict[Any, int] = {}
        for pos, value in enumerate(self.columns[key.name]):
            if value is not None and value not in index:
                index[value] = pos
        stats = {"inserted": 0, "updated": 0, "skipped": 0}
        new_rows: List[Dict[str, Any]] = []
        for row in clean:
            kv = row.get(on)
            if kv is None:
                raise ValueError(f"merge_insert: null key in {on}")
            if kv in index:
                if policy == "skip":
                    stats["skipped"] += 1
                    continue
                pos = index[kv]
                for f in self.schema.fields:
                    if f.name == on:
                        continue
                    self.columns[f.name][pos] = row[f.name]
                stats["updated"] += 1
                continue
            index[kv] = -1
            new_rows.append(row)
        if new_rows:
            for f in self.schema.fields:
                self.columns[f.name].extend(r[f.name] for r in new_rows)
            self.fragments.append(len(new_rows))
            stats["inserted"] = len(new_rows)
        audit("merge_insert", table=self.name, on=on, **stats)
        if stats["inserted"] or stats["updated"]:
            self._commit("merge_insert", stats["inserted"] + stats["updated"])
        return stats

    def delete(self, where: Any) -> int:
        self._guard_write()
        pred = parse_where(where, self.schema.names())
        if pred is None:
            raise ValueError("delete needs a where expression")
        keep = [i for i in range(self.nrows) if not pred(self.row(i))]
        removed = self.nrows - len(keep)
        if removed:
            self.columns = {name: [values[i] for i in keep]
                            for name, values in self.columns.items()}
            self.fragments = [len(keep)] if keep else []
            audit("delete", table=self.name, removed=removed)
            self._commit("delete", removed)
        return removed

    def update(self, where: Any, values: Dict[str, Any]) -> int:
        self._guard_write()
        pred = parse_where(where, self.schema.names())
        if pred is None:
            raise ValueError("update needs a where expression")
        if not isinstance(values, dict) or not values:
            raise ValueError("update needs a non-empty JSON object")
        for name in values:
            self.schema.require(name)
        changed = 0
        for i in range(self.nrows):
            if not pred(self.row(i)):
                continue
            for name, value in values.items():
                self.columns[name][i] = self.schema.require(name).coerce(value)
            changed += 1
        if changed:
            audit("update", table=self.name, rows=changed)
            self._commit("update", changed)
        return changed

    def compact(self) -> Dict[str, Any]:
        """Merge fragments (Lance compact_files parity)."""
        self._guard_write()
        before = len(self.fragments)
        self.fragments = [self.nrows] if self.nrows else []
        audit("compact", table=self.name, fragments_before=before)
        if before > 1:
            self._commit("compact", 0)
        return {"fragments_before": before,
                "fragments_after": len(self.fragments), "rows": self.nrows}

    # ---- reads
    def count_rows(self, where: Any = "") -> int:
        pred = parse_where(where, self.schema.names())
        if pred is None:
            return self.nrows
        return sum(1 for i in range(self.nrows) if pred(self.row(i)))

    def to_rows(self, where: Any = "", limit: int = 0,
                columns: Optional[Sequence[str]] = None,
                include_rowid: bool = False) -> List[Dict[str, Any]]:
        pred = parse_where(where, self.schema.names())
        names = [str(c) for c in columns] if columns else self.schema.names()
        for name in names:
            self.schema.require(name)
        out: List[Dict[str, Any]] = []
        cap = int(limit or 0)
        for i in range(self.nrows):
            row = self.row(i)
            if pred is not None and not pred(row):
                continue
            picked = {n: row[n] for n in names}
            if include_rowid:
                picked["_rowid"] = i
            out.append(picked)
            if cap and len(out) >= cap:
                break
        return out

    # ---- indexes
    def _positions(self, where: Any) -> Optional[List[int]]:
        pred = parse_where(where, self.schema.names())
        if pred is None:
            return None
        col = pred.simple_eq[0] if pred.simple_eq else None
        if col and col in self._scalar:
            op = "="
            value = pred.simple_eq[1]
            candidates = self._scalar[col].eq(value)
            return [i for i in candidates
                    if (op == "=" and i < self.nrows and pred(self.row(i)))]
        return [i for i in range(self.nrows) if pred(self.row(i))]

    def create_scalar_index(self, column: str) -> Dict[str, Any]:
        self.schema.require(column)
        if self.schema.require(column).type == "vector":
            raise ValueError("scalar index cannot target a vector column")
        idx = ScalarIndex(column).build(self.columns[column])
        self._scalar[column] = idx
        audit("scalar_index", table=self.name, column=column)
        return idx.stats()

    def _scalar_index(self, column: str) -> ScalarIndex:
        if column not in self._scalar:
            self.schema.require(column)
            self._scalar[column] = ScalarIndex(column).build(
                self.columns[column])
        return self._scalar[column]

    def create_fts_index(self, column: str, k1: float = 1.2,
                         b: float = 0.75) -> Dict[str, Any]:
        self.schema.require(column)
        idx = FTSIndex(column, k1, b).build(self.columns[column])
        self._fts[column] = idx
        self._fts_cfg[column] = {"k1": float(k1), "b": float(b)}
        audit("fts_index", table=self.name, column=column)
        return idx.stats()

    def create_vector_index(self, column: str, kind: str = "ivf_flat",
                            metric: str = "l2", num_partitions: int = 8,
                            num_sub_vectors: int = 4, nbits: int = 4,
                            nprobes: int = 4, refine_factor: int = 1
                            ) -> Dict[str, Any]:
        field = self.schema.require(column)
        if field.type != "vector":
            raise ValueError(f"{column} is not a vector column")
        idx = VectorIndex(column, field.dim, metric, kind, num_partitions,
                          num_sub_vectors, nbits, nprobes, refine_factor)
        positions, vectors = self._vector_data(column)
        idx.build(positions, vectors)
        self._vector[column] = idx
        self._vector_cfg[column] = idx.config()
        audit("vector_index", table=self.name, column=column, kind=kind,
              metric=metric, indexed=len(positions))
        return idx.stats()

    def _vector_data(self, column: str) -> Tuple[List[int], List[List[float]]]:
        field = self.schema.require(column)
        if field.type != "vector":
            raise ValueError(f"{column} is not a vector column")
        positions, vectors = [], []
        for i, vec in enumerate(self.columns[column]):
            if vec is None:
                continue
            positions.append(i)
            vectors.append(list(vec))
        return positions, vectors

    def _vector_index(self, column: str) -> VectorIndex:
        if column not in self._vector:
            field = self.schema.require(column)
            cfg = self._vector_cfg.get(column) or {}
            idx = VectorIndex.from_config({**cfg, "column": column,
                                           "dim": field.dim})
            positions, vectors = self._vector_data(column)
            idx.build(positions, vectors)
            self._vector[column] = idx
        return self._vector[column]

    # ---- search
    def search_vector(self, column: str, query: Any, k: int = 10,
                      where: Any = "", prefilter: bool = True,
                      nprobes: Optional[int] = None,
                      refine_factor: Optional[int] = None
                      ) -> List[Dict[str, Any]]:
        idx = self._vector_index(column)
        allowed = self._positions(where) if prefilter else None
        hits = idx.search(as_vector(query), k, allowed, nprobes, refine_factor)
        rows: List[Dict[str, Any]] = []
        pred = None if prefilter else parse_where(where,
                                                  self.schema.names())
        for pos, dist in hits:
            if pred is not None and not pred(self.row(pos)):
                continue
            row = self.row(pos)
            row["_distance"] = round(float(dist), 6)
            row["_rowid"] = pos
            rows.append(row)
        return rows[:max(1, min(int(k or 1), MAX_K))]

    def search_text(self, column: str, query: Any, k: int = 10,
                    where: Any = "") -> List[Dict[str, Any]]:
        if column not in self._fts:
            cfg = self._fts_cfg.get(column) or {}
            self.create_fts_index(column, float(cfg.get("k1", 1.2)),
                                  float(cfg.get("b", 0.75)))
        allowed = self._positions(where)
        hits = self._fts[column].search(query, k, allowed)
        rows = []
        for pos, score in hits:
            row = self.row(pos)
            row["_score"] = round(float(score), 6)
            row["_rowid"] = pos
            rows.append(row)
        return rows

    def hybrid_search(self, vector_column: str, text_column: str,
                      query_text: Any, query_vector: Any, k: int = 10,
                      where: Any = "", reranker: Any = None,
                      candidates: int = 0
                      ) -> List[Dict[str, Any]]:
        width = int(candidates or max(k * 3, k + 5))
        vec_rows = self.search_vector(vector_column, query_vector, width, where)
        txt_rows = self.search_text(text_column, query_text, width, where)
        ranker = reranker or RRFReranker()
        out = ranker.rerank(vec_rows, txt_rows, k)
        audit("hybrid", table=self.name, k=int(k), fused=len(out),
              reranker=getattr(ranker, "name", "custom"))
        return out

    # ---- stats / persistence
    def stats(self) -> Dict[str, Any]:
        return {"name": self.name, "rows": self.nrows, "version": self.version,
                "columns": len(self.schema.fields),
                "fragments": len(self.fragments),
                "vector_columns": self.schema.vector_columns(),
                "scalar_indexes": {c: i.stats() for c, i in self._scalar.items()},
                "fts_indexes": {c: i.stats() for c, i in self._fts.items()},
                "vector_indexes": {c: i.stats() for c, i in self._vector.items()},
                "checked_out_at": self.checked_out_at}

    def to_dict(self) -> Dict[str, Any]:
        keep = sorted(self.history)[-PERSIST_HISTORY:]
        return {"name": self.name, "schema": self.schema.to_dict(),
                "columns": {k: list(v) for k, v in self.columns.items()},
                "version": self.version, "manifest": list(self.manifest),
                "history": [{"version": v, "columns": {
                    k: list(val) for k, val in self.history[v].items()}}
                    for v in keep],
                "fragments": list(self.fragments),
                "vector_cfg": {k: dict(v) for k, v in self._vector_cfg.items()},
                "fts_cfg": {k: dict(v) for k, v in self._fts_cfg.items()}}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LanceTable":
        schema = Schema.from_dict(data.get("schema") or {})
        t = cls(str(data.get("name", "")), schema)
        raw = data.get("columns") or {}
        t.columns = {f.name: list(raw.get(f.name) or [])
                     for f in schema.fields}
        width = len(next(iter(t.columns.values()))) if t.columns else 0
        for name, values in t.columns.items():
            if len(values) != width:
                raise ValueError(f"column {name} length mismatch on load")
        t.version = int(data.get("version", 0))
        t.manifest = [dict(m) for m in (data.get("manifest") or [])]
        t.history = {}
        for item in data.get("history") or []:
            v = int(item.get("version", 0))
            t.history[v] = {f.name: list((item.get("columns") or {})
                                        .get(f.name) or [])
                            for f in schema.fields}
        t.fragments = [int(x) for x in (data.get("fragments") or [])] \
            or ([width] if width else [])
        t._vector_cfg = {str(k): dict(v) for k, v in
                         (data.get("vector_cfg") or {}).items()}
        t._fts_cfg = {str(k): dict(v) for k, v in
                      (data.get("fts_cfg") or {}).items()}
        return t


# --------------------------------------------------------------------- DB
class LanceDB:
    """Named table database persisted as one atomic JSON document."""

    def __init__(self, path: Optional[Any] = None):
        self.path = Path(path) if path else state_path()
        self.tables: Dict[str, LanceTable] = {}

    # ---- persistence
    def load(self) -> "LanceDB":
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("state is not an object")
        except Exception:
            self.tables = {}
            return self
        out: Dict[str, LanceTable] = {}
        for name, blob in (data.get("tables") or {}).items():
            try:
                table = LanceTable.from_dict(blob)
                table.name = str(name)
                out[str(name)] = table
            except Exception:
                continue
        self.tables = out
        return self

    def save(self) -> str:
        payload = {"version": VERSION, "license": LICENSE,
                   "tables": {n: t.to_dict() for n, t in self.tables.items()}}
        _atomic_write(self.path, json.dumps(payload, ensure_ascii=False))
        return str(self.path)

    # ---- table ops
    def create_table(self, name: str, data: Optional[Sequence[Dict[str, Any]]] = None,
                     schema: Optional[Schema] = None,
                     mode: str = "create") -> LanceTable:
        n = str(name or "").strip()
        if not n or len(n) > 64 or any(c in n for c in "/\\\n\t"):
            raise ValueError("invalid table name")
        mdl = str(mode or "create").lower()
        if mdl not in ("create", "overwrite", "append"):
            raise ValueError("mode must be create | overwrite | append")
        exists = n in self.tables
        if exists and mdl == "create":
            raise ValueError(f"table already exists: {n}")
        if not exists and mdl == "append":
            raise ValueError(f"append needs an existing table: {n}")
        rows = list(data or [])
        if not exists or mdl == "overwrite":
            sch = schema or (Schema.from_dicts(rows) if rows
                             else Schema([Field("id", "str")]))
            table = LanceTable(n, sch)
            if rows:
                table.add(rows)
        else:
            table = self.tables[n]
            if rows:
                table.add(rows)
        self.tables[n] = table
        audit("create_table", table=n, mode=mdl, rows=table.nrows)
        return table

    def open_table(self, name: str) -> LanceTable:
        n = str(name or "").strip()
        if n not in self.tables:
            raise KeyError(f"unknown table: {n}")
        return self.tables[n]

    def drop_table(self, name: str) -> bool:
        return self.tables.pop(str(name or "").strip(), None) is not None

    def table_names(self) -> List[str]:
        return sorted(self.tables)

    def stats(self) -> Dict[str, Any]:
        return {"version": VERSION, "license": LICENSE, "source": SOURCE,
                "tables": {n: t.stats() for n, t in self.tables.items()},
                "total_rows": sum(t.nrows for t in self.tables.values()),
                "state": str(self.path)}


def connect(path: Optional[Any] = None) -> LanceDB:
    return LanceDB(path).load()


def db() -> LanceDB:
    return connect()


# --------------------------------------------------------------------- demo
def demo(seed: int = SEED) -> Dict[str, Any]:
    """End-to-end deterministic demo; returns measured checks."""
    checks: List[Dict[str, Any]] = []

    def check(name: str, ok: bool, detail: Any = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rows = [
        {"id": "d1", "text": "OKTIMAS uses Docker for sandboxed agent tools",
         "topic": "infra", "year": 2024, "vec": [1.0, 0.0, 0.0, 0.0]},
        {"id": "d2", "text": "FAISS provides IVF and HNSW vector indexes",
         "topic": "search", "year": 2024, "vec": [0.9, 0.1, 0.0, 0.0]},
        {"id": "d3", "text": "GraphRAG builds community reports over entities",
         "topic": "search", "year": 2025, "vec": [0.0, 1.0, 0.0, 0.0]},
        {"id": "d4", "text": "BGE reranker scores query passage pairs",
         "topic": "ranking", "year": 2025, "vec": [0.0, 0.9, 0.1, 0.0]},
        {"id": "d5", "text": "LanceDB stores columnar tables with versions",
         "topic": "storage", "year": 2026, "vec": [0.0, 0.0, 1.0, 0.0]},
    ]
    store = LanceDB(":memory:")
    table = store.create_table("docs", rows)
    check("create_table", table.nrows == 5, table.nrows)

    table.merge_insert([{"id": "d5", "text": "LanceDB keeps table versions and "
                         "scalar indexes", "topic": "storage", "year": 2026,
                         "vec": [0.0, 0.0, 1.0, 0.0]}], on="id")
    check("merge_insert_update", table.count_rows("id = 'd5'") == 1,
          table.nrows)
    check("update_text_applied",
          "scalar indexes" in table.row(4)["text"], table.row(4)["text"])

    table.add([{"id": "d6", "text": "hybrid search fuses BM25 with vectors",
                "topic": "search", "year": 2026, "vec": [0.5, 0.5, 0.0, 0.0]}])
    check("add_row", table.nrows == 6, table.nrows)

    check("where_and", table.count_rows("topic = 'search' AND year >= 2025") == 2,
          table.count_rows("topic = 'search' AND year >= 2025"))
    check("where_or", table.count_rows("topic = 'infra' OR topic = 'ranking'") == 2,
          table.count_rows("topic = 'infra' OR topic = 'ranking'"))
    check("where_like", table.count_rows("text LIKE '%vector%'") == 2,
          table.count_rows("text LIKE '%vector%'"))
    check("where_in", table.count_rows("year IN (2024, 2026)") == 4,
          table.count_rows("year IN (2024, 2026)"))

    table.create_scalar_index("topic")
    check("scalar_index_hits",
          len(table._positions("topic = 'search'")) == 3,
          len(table._positions("topic = 'search'")))

    table.create_vector_index("vec", kind="ivf_flat", metric="cosine",
                              num_partitions=3, nprobes=3)
    hits = table.search_vector("vec", [1.0, 0.0, 0.0, 0.0], 2)
    check("vector_search", hits and hits[0]["id"] in ("d1", "d2"), hits[0]["id"])
    filtered = table.search_vector("vec", [1.0, 0.0, 0.0, 0.0], 3,
                                   where="topic = 'search'")
    check("vector_prefilter",
          bool(filtered) and all(r["topic"] == "search" for r in filtered),
          [r["id"] for r in filtered])

    fts = table.search_text("text", "vector indexes", 2)
    check("fts_bm25", bool(fts) and fts[0]["id"] == "d2",
          [(r["id"], r["_score"]) for r in fts])

    hybrid = table.hybrid_search("vec", "text", "vector indexes",
                                 [1.0, 0.0, 0.0, 0.0], k=3)
    check("hybrid_rrf", bool(hybrid) and hybrid[0]["id"] == "d2",
          [(r["id"], r["_relevance_score"]) for r in hybrid])

    first = table.version
    table.delete("id = 'd6'")
    check("delete_row", table.nrows == 5, table.nrows)
    snap = table.checkout(first)
    check("checkout_time_travel", snap.nrows == 6, snap.nrows)
    table.restore(first)
    check("restore_version", table.nrows == 6, table.nrows)

    table.compact()
    check("compact", len(table.fragments) == 1, table.fragments)

    store.save() if store.path != Path(":memory:") else None
    roundtrip = LanceTable.from_dict(table.to_dict())
    check("persistence_roundtrip",
          roundtrip.nrows == table.nrows
          and roundtrip.search_text("text", "vector", 1)[0]["id"] == "d2",
          roundtrip.nrows)
    check("audit_chain", verify_audit()["ok"], verify_audit()["entries"])

    return {"checks": checks,
            "passed": sum(1 for c in checks if c["ok"]),
            "total": len(checks),
            "ok": all(c["ok"] for c in checks)}


# -------------------------------------------------------------------- bench
def bench(n: int = 600, dim: int = 16, k: int = 5, seed: int = SEED
          ) -> Dict[str, Any]:
    """Deterministic timings: ingest, index build, vector/FTS/filtered search."""
    import random
    rng = random.Random(seed)
    words = ["agent", "vector", "index", "table", "version", "search",
             "graph", "cache", "prompt", "rerank", "sandbox", "memory"]
    centers = [[rng.uniform(-1, 1) for _ in range(dim)] for _ in range(8)]
    rows = []
    for i in range(n):
        c = centers[i % len(centers)]
        rows.append({
            "id": f"b{i:05d}",
            "text": " ".join(rng.choice(words) for _ in range(8)),
            "topic": f"t{i % 8}",
            "year": 2020 + (i % 7),
            "vec": [c[j] + rng.gauss(0, 0.1) for j in range(dim)],
        })
    out: Dict[str, Any] = {"n": n, "dim": dim, "k": k}
    store = LanceDB(":memory:")
    t0 = time.perf_counter()
    table = store.create_table("bench", rows)
    out["ingest_ms"] = round((time.perf_counter() - t0) * 1000, 2)

    t0 = time.perf_counter()
    table.create_vector_index("vec", kind="ivf_flat", num_partitions=8,
                              nprobes=3)
    out["ivf_build_ms"] = round((time.perf_counter() - t0) * 1000, 2)

    t0 = time.perf_counter()
    table.create_vector_index("vec", kind="ivf_pq", num_partitions=8,
                              num_sub_vectors=4, nbits=4, nprobes=3)
    out["pq_build_ms"] = round((time.perf_counter() - t0) * 1000, 2)

    table.create_scalar_index("topic")
    table.create_fts_index("text")
    queries = [[c[j] + rng.gauss(0, 0.1) for j in range(dim)]
               for c in centers[:4]]

    t0 = time.perf_counter()
    for q in queries:
        table.search_vector("vec", q, k)
    out["vector_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    t0 = time.perf_counter()
    for q in queries:
        table.search_vector("vec", q, k, where="topic = 't0'")
    out["filtered_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)

    t0 = time.perf_counter()
    for _ in range(4):
        table.search_text("text", "agent vector index", k)
    out["fts_ms"] = round((time.perf_counter() - t0) * 1000 / 4, 2)

    t0 = time.perf_counter()
    for q in queries:
        table.hybrid_search("vec", "text", "agent vector", q, k)
    out["hybrid_ms"] = round((time.perf_counter() - t0) * 1000 / len(queries), 2)
    out["table_bytes"] = len(json.dumps(table.to_dict()))
    return out


# --------------------------------------------------------------------- tool
def stats() -> Dict[str, Any]:
    return db().stats()


def check_view() -> str:
    g = stats()
    names = ", ".join(g["tables"]) or "-"
    return (f"🗄️ LANCEDB LAYER {VERSION} [{LICENSE}]\n"
            f"   tables={len(g['tables'])} rows={g['total_rows']} "
            f"({names})\n   state={g['state']}\n   {_USAGE}")


def _rows_from_json(text: str) -> List[Dict[str, Any]]:
    payload = json.loads(str(text or "").strip() or "{}")
    if isinstance(payload, dict):
        return [payload]
    if isinstance(payload, list) and all(isinstance(r, dict) for r in payload):
        return payload
    raise ValueError("data must be a JSON object or array of objects")


def _mask(row: Dict[str, Any], vector_columns: Sequence[str]) -> Dict[str, Any]:
    out = dict(row)
    for col in vector_columns:
        if col in out and isinstance(out[col], list):
            out[col] = f"<vector:{len(out[col])}>"
    return out


def tool_lancedb(op: str = "check", table: str = "", data: str = "",
                 where: str = "", query: str = "", vector: str = "",
                 k: int = 5, column: str = "", kind: str = "ivf_flat",
                 metric: str = "l2", version: int = 0, key: str = "id",
                 vector_column: str = "", text_column: str = "",
                 limit: int = 20, mode: str = "create") -> str:
    """Registry tool `lancedb` — never raises."""
    action = str(op or "check").strip().casefold()
    try:
        if action in ("check", "status", "help"):
            return check_view()
        if action == "tables":
            return "✅ " + json.dumps({"tables": db().table_names()},
                                     ensure_ascii=False)
        if action == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)[:8000]
        if action == "create":
            store = db()
            rows = _rows_from_json(data) if str(data or "").strip() else []
            t = store.create_table(table, rows, mode=mode)
            store.save()
            return "✅ " + json.dumps(t.stats(), ensure_ascii=False)[:4000]
        if action == "drop":
            store = db()
            ok = store.drop_table(table)
            store.save()
            audit("drop_table", table=table, ok=ok)
            return "✅ dropped " + table if ok else "❌ unknown table " + table
        if action == "add":
            store = db()
            t = store.open_table(table)
            rows = _rows_from_json(data)
            t.add(rows)
            store.save()
            return f"✅ added={len(rows)} rows={t.nrows} version={t.version}"
        if action == "upsert":
            store = db()
            t = store.open_table(table)
            out = t.merge_insert(_rows_from_json(data), on=key or "id")
            store.save()
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if action == "delete":
            store = db()
            t = store.open_table(table)
            removed = t.delete(where)
            store.save()
            return f"✅ removed={removed} rows={t.nrows} version={t.version}"
        if action == "update":
            store = db()
            t = store.open_table(table)
            changed = t.update(where, json.loads(data or "{}"))
            store.save()
            return f"✅ updated={changed} rows={t.nrows}"
        if action in ("rows", "count"):
            t = db().open_table(table)
            if action == "count":
                return f"✅ {t.count_rows(where)} rows"
            rows = t.to_rows(where, int(limit), include_rowid=True)
            return "✅ " + json.dumps(
                [_mask(r, t.schema.vector_columns()) for r in rows],
                ensure_ascii=False)[:8000]
        if action == "index":
            store = db()
            t = store.open_table(table)
            field = t.schema.require(column)
            if field.type == "vector":
                out = t.create_vector_index(column, kind or "ivf_flat",
                                            metric or "l2")
            else:
                out = t.create_scalar_index(column)
            store.save()
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if action == "fts":
            store = db()
            t = store.open_table(table)
            rows = t.search_text(column, query, int(k), where)
            store.save()
            return "✅ " + json.dumps(
                [{"_rowid": r["_rowid"], "_score": r["_score"],
                  **{kk: vv for kk, vv in r.items()
                     if not kk.startswith("_") and kk not in
                     t.schema.vector_columns()}} for r in rows],
                ensure_ascii=False)[:8000]
        if action == "search":
            t = db().open_table(table)
            rows = t.search_vector(column or "", as_vector(vector), int(k),
                                   where)
            return "✅ " + json.dumps(
                [{"_rowid": r["_rowid"], "_distance": r["_distance"],
                  **{kk: vv for kk, vv in r.items()
                     if not kk.startswith("_") and kk not in
                     t.schema.vector_columns()}} for r in rows],
                ensure_ascii=False)[:8000]
        if action == "hybrid":
            t = db().open_table(table)
            rows = t.hybrid_search(vector_column, text_column, query,
                                   as_vector(vector), int(k), where)
            return "✅ " + json.dumps(
                [{kk: vv for kk, vv in r.items()
                  if kk not in t.schema.vector_columns()} for r in rows],
                ensure_ascii=False)[:8000]
        if action == "versions":
            t = db().open_table(table)
            return "✅ " + json.dumps(t.versions(), ensure_ascii=False)[:8000]
        if action == "checkout":
            t = db().open_table(table).checkout(int(version))
            rows = t.to_rows("", int(limit), include_rowid=True)
            return "✅ " + json.dumps(
                {"version": t.version, "rows": t.nrows,
                 "sample": [_mask(r, t.schema.vector_columns()) for r in rows]},
                ensure_ascii=False)[:8000]
        if action == "restore":
            store = db()
            t = store.open_table(table)
            v = t.restore(int(version))
            store.save()
            return f"✅ restored {table} -> version={v} rows={t.nrows}"
        if action == "compact":
            store = db()
            t = store.open_table(table)
            out = t.compact()
            store.save()
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if action == "demo":
            return "✅ " + json.dumps(demo(), ensure_ascii=False)[:8000]
        if action == "bench":
            return "✅ " + json.dumps(bench(), ensure_ascii=False)[:8000]
        if action == "audit":
            path = audit_path()
            if not path.exists():
                return "🗄️ lancedb audit: khaali"
            lines = path.read_text(encoding="utf-8").splitlines()
            return "\n".join(lines[-max(1, min(int(limit), 200)):])
        if action == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        if action == "reset":
            store = db()
            names = store.table_names()
            store.tables = {}
            store.save()
            audit("reset", tables=len(names))
            return f"✅ reset ({len(names)} tables cleared)"
        return "❌ " + _USAGE
    except Exception as exc:                    # noqa: BLE001
        return "❌ lancedb %s: %s: %s" % (action, type(exc).__name__,
                                          str(exc)[:160])


def lancedb_get_info() -> Dict[str, Any]:
    return {"name": "lancedb", "version": VERSION, "license": LICENSE,
            "upstream": "lancedb/lancedb",
            "features": ["schema", "add", "merge_insert", "delete", "update",
                         "versions", "checkout", "restore", "compact",
                         "scalar_index", "vector_index", "fts", "hybrid_rrf",
                         "prefilter", "save/load"],
            "routes": ["lancedb", "lance"]}


def handle_lancedb_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    if not t:
        return None
    head, _, rest = t.partition(" ")
    if head.casefold() not in ("lancedb", "lance"):
        return None
    if not rest.strip():
        return tool_lancedb("check")
    sub, _, tail = rest.partition(" ")
    sub = sub.casefold()
    audit("command", sub=sub)

    if sub in ("check", "status", "help", "tables", "stats", "demo", "bench",
               "verify", "reset"):
        return tool_lancedb(sub)
    if sub == "index":
        name, _, col = tail.partition(" ")
        return tool_lancedb("index", table=name, column=col.strip())
    if sub == "versions":
        return tool_lancedb("versions", table=tail.strip())
    if sub in ("compact", "drop"):
        return tool_lancedb(sub, table=tail.strip())
    if sub in ("checkout", "restore"):
        name, _, ver = tail.partition(" ")
        if not ver.strip().isdigit():
            return f"❌ lancedb {sub} <table> <version>"
        return tool_lancedb(sub, table=name, version=int(ver))
    if sub == "create":
        name, _, payload = tail.partition(" ")
        return tool_lancedb("create", table=name, data=payload.strip())
    if sub == "add":
        name, _, payload = tail.partition(" ")
        return tool_lancedb("add", table=name, data=payload.strip())
    if sub == "upsert":
        name, _, tail2 = tail.partition(" ")
        key, _, payload = tail2.partition(" ")
        return tool_lancedb("upsert", table=name, key=key, data=payload.strip())
    if sub == "delete":
        name, _, expr = tail.partition(" ")
        return tool_lancedb("delete", table=name, where=expr.strip())
    if sub == "update":
        name, _, tail2 = tail.partition(" ")
        expr, _, payload = tail2.partition("|")
        return tool_lancedb("update", table=name, where=expr.strip(),
                            data=payload.strip())
    if sub in ("rows", "count"):
        name, _, expr = tail.partition(" ")
        return tool_lancedb(sub, table=name, where=expr.strip())
    if sub == "search":
        name, _, tail2 = tail.partition(" ")
        col, _, tail3 = tail2.partition(" ")
        vec, _, kk = tail3.partition(" ")
        return tool_lancedb("search", table=name, column=col,
                            vector=vec, k=int(kk) if kk.strip().isdigit() else 5)
    if sub == "fts":
        name, _, tail2 = tail.partition(" ")
        col, _, q = tail2.partition(" ")
        return tool_lancedb("fts", table=name, column=col, query=q.strip())
    if sub == "hybrid":
        name, _, tail2 = tail.partition(" ")
        vcol, _, tail3 = tail2.partition(" ")
        tcol, _, payload = tail3.partition(" ")
        query, _, vec = payload.partition("|")
        return tool_lancedb("hybrid", table=name, vector_column=vcol,
                            text_column=tcol, query=query.strip(),
                            vector=vec.strip())
    if sub == "audit":
        return tool_lancedb("audit", limit=int(tail) if tail.strip().isdigit()
                            else 20)
    return "❌ " + _USAGE


if __name__ == "__main__":                       # pragma: no cover
    print(check_view())
