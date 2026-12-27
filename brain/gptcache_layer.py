"""GPTCache Layer — brain/gptcache_layer.py

Feature adopted: zilliztech/GPTCache (**MIT**, LICENSE verbatim + ORIGIN.md in
`external/gptcache/`). Gap-check: OKTIMAS mein `brain/gptcache_integration.py`
sirf ek khokhla adapter hai (`import gptcache` + memory_layer wrap) — asli
**semantic LLM cache** kahin nahi thi. Har LLM call dobara paisa aur waqt
kharch karti thi, chahe wahi sawal pehle aa chuka ho.

Native house port (stdlib-only, offline, deterministic):

  * HashingEmbedder      — deterministic character n-gram + word/bi-gram
                           hashing embedder (no model download, no API key)
  * cache key builder    — prompt normalization + scope key (model, system
                           prompt, params) so galat model/temperature ka
                           jawab KABHI hit nahi hota
  * similarity evaluator — 3 stage: exact key -> vector cosine -> scope filter
  * storage backends     — atomic JSON document *aur* SQLite (WAL) row store
  * eviction             — TTL (fixed + sliding), LRU, LFU, FIFO, max_bytes
  * stats                — hits, misses, hit-rate, saved tokens/dollars/ms
  * namespaces           — per-ns threshold, ttl, policy, mode, caps
  * cached_call()        — injectable llm_fn wrapper (khud koi network call
                           nahi karta; function aap dete ho)
  * hash-chained redacted audit (prompts/responses kabhi log nahi hotay)

GPTCache parity notes (honest):
  * Upstream 5 components: LLM Adapter, Embedding Generator, Cache Storage,
    Vector Store, Cache Manager + Similarity Evaluator. Yahan LLM adapter ki
    jagah `cached_call(llm_fn)` hai (provider-agnostic), embedding pluggable
    hai (default local hashing), storage JSON/SQLite, vector store apna FAISS
    layer (`IndexFlat` cosine), evaluator exact->vector->scope.
  * Upstream ONNX / SentenceTransformers / Milvus / Redis backends optional
    hain; yahan sirf offline stdlib pieces adopt kiye (no download, no key).
  * Similarity threshold semantic hit ke liye zaroori hai — default measured
    hai (docs/gptcache_layer.md), per-namespace tune ho sakta hai.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import sqlite3
import threading
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from brain.faiss_layer import IndexFlat

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/zilliztech/GPTCache"
LICENSE = "MIT"
SEED = 1337

POLICIES = ("lru", "lfu", "fifo", "ttl")
EVAL_MODES = ("hybrid", "exact", "semantic")
BACKENDS = ("json", "sqlite")

EMBED_DIM_DEFAULT = 256
THRESHOLD_DEFAULT = 0.75
THRESHOLD_MIN = 0.30
THRESHOLD_MAX = 1.00
MAX_ENTRIES_DEFAULT = 5_000
MAX_ENTRIES_CAP = 200_000
MAX_BYTES_DEFAULT = 64 * 1024 * 1024
MAX_TEXT = 200_000
MAX_RESPONSE = 400_000
MAX_NS_LEN = 48
ASSUMED_LLM_MS_DEFAULT = 1_200.0
SAVE_THROTTLE_S = 2.0
SIM_LEX_WEIGHT = 0.65
SIM_COS_WEIGHT = 0.35

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "gptcache_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "gptcache_audit.jsonl"

_STAT_KEYS = (
    "lookups", "hits_exact", "hits_semantic", "misses", "expired",
    "evictions", "puts", "deletes", "clears", "saved_tokens", "saved_cost",
    "saved_ms", "errors",
)

LOCK = threading.RLock()

_USAGE = (
    "gptcache: check | stats | ns | list [ns] | get <ns> <prompt...> | "
    "put <ns> <json> | warm <ns> <json> | ask <ns> <prompt...> | "
    "delete <key> | evict [ns] | flush <ns> yes | config <ns> <json> | "
    "export <ns> | demo | bench [n] | audit [n] | verify"
)


# ------------------------------------------------------------------ plumbing
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_GPTCACHE_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_GPTCACHE_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _iso(epoch: Any) -> str:
    try:
        ts = float(epoch)
    except (TypeError, ValueError):
        return ""
    if ts <= 0:
        return ""
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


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
    re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}"),
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-]{12,}"),
    re.compile(r"(?i)\b(api[_-]?key|token|secret|password|passwd)"
               r"\b\s*[:=]\s*(\S{6,})"),
)


def mask_secrets(text: Any) -> str:
    """Mask anything that looks like a credential (pehle 4 chars rehte hain)."""
    s = "" if text is None else str(text)
    for rx in _SECRET_RES:
        if rx.pattern.lower().startswith("(?i)\\b(api"):
            def _sub(m: "re.Match[str]") -> str:
                keep = (m.group(2) or "")[:4]
                return f"{m.group(1)}={'*' * 6}{keep}"
            s = rx.sub(_sub, s)
        elif "bearer" in rx.pattern.lower():
            s = rx.sub(lambda m: f"{m.group(1)} ****", s)
        else:
            s = rx.sub(lambda m: m.group(0)[:4] + "*" * 6, s)
    return s


_AUDIT_CACHE: Dict[str, Dict[str, Any]] = {}


def _last_hash(path: Path) -> str:
    """Last chain hash — tail-read + in-memory cache (poori file read nahi)."""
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
    """Append-only hash-chained audit. Prompts/responses NEVER logged."""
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
    """Recompute the hash chain; empty `broken` means intact."""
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
    n = max(1, min(int(limit or 20), 200))
    return lines[-n:]


# --------------------------------------------------------------- text helpers
def normalize_prompt(text: Any) -> str:
    """NFKC + casefold + whitespace collapse + edge punctuation strip."""
    s = unicodedata.normalize("NFKC", "" if text is None else str(text))
    s = s.casefold()
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip(" \t\r\n.,;:!?\"'`~|")
    return s


def canon_params(params: Any) -> Dict[str, Any]:
    """Deterministic param map (order-insensitive, JSON-safe scalars)."""
    if params is None:
        return {}
    if isinstance(params, str):
        txt = params.strip()
        if not txt:
            return {}
        data = json.loads(txt)
        if not isinstance(data, dict):
            raise ValueError("params must be a JSON object")
        return canon_params(data)
    if not isinstance(params, dict):
        raise ValueError("params must be a dict / JSON object")
    out: Dict[str, Any] = {}
    for key in sorted(params):
        val = params[key]
        name = str(key)[:48]
        if isinstance(val, bool):
            out[name] = bool(val)
        elif isinstance(val, (int, float)) and not isinstance(val, bool):
            out[name] = float(val)
        elif val is None:
            out[name] = None
        else:
            out[name] = str(val)[:120]
    return out


def scope_key(ns: str, model: str, system: str, params: Any) -> str:
    """Isolation key: same text under another model/params can never collide."""
    payload = {
        "ns": str(ns or "default"),
        "model": str(model or ""),
        "system": normalize_prompt(system),
        "params": canon_params(params),
    }
    return _sha(json.dumps(payload, sort_keys=True, ensure_ascii=False))[:32]


def cache_key(scope: str, prompt: Any) -> str:
    norm = normalize_prompt(prompt)
    if not norm:
        raise ValueError("empty prompt")
    return _sha(f"{scope}\x1f{norm}")


# ---------------------------------------------------------------- similarity
_CONTRACTIONS = (
    ("what's", "what is"), ("how's", "how is"), ("where's", "where is"),
    ("who's", "who is"), ("it's", "it is"), ("i'm", "i am"),
    ("don't", "do not"), ("doesn't", "does not"), ("can't", "cannot"),
    ("won't", "will not"), ("isn't", "is not"), ("aren't", "are not"),
    ("let's", "let us"), ("that's", "that is"), ("there's", "there is"),
)

STOPWORDS = frozenset(
    "a an the is are was were be been being am do does did doing have has "
    "had having i me my mine myself you your yours u we us our ours they "
    "them their theirs he she his her hers it its this that these those of "
    "to in on at for with about from by as into onto over under after "
    "and or but if then than so such can could should would may might must "
    "will shall just please also very really how what when where who which "
    "why whom whose".split()
)

SYNONYMS = {
    "summarise": "summarize",
    "summarised": "summarize",
    "summarizing": "summarize",
    "summarization": "summarize",
    "organise": "organize",
    "organised": "organize",
    "colour": "color",
    "colours": "color",
    "whats": "what",
    "hows": "how",
    "utilise": "use",
    "utilize": "use",
}


def content_tokens(text: Any) -> Dict[str, float]:
    """Stopword-stripped, light-stemmed, synonym-mapped token weights."""
    s = normalize_prompt(text)
    for src, dst in _CONTRACTIONS:
        s = s.replace(src, dst)
    out: Dict[str, float] = {}
    for raw in _WORD_RE.findall(s):
        tok = raw
        if len(tok) < 2 or tok in STOPWORDS:
            continue
        if tok.endswith("s") and not tok.endswith("ss") and len(tok) > 3:
            tok = tok[:-1]
        if tok.endswith("ing") and len(tok) > 6:
            tok = tok[:-3]
        if tok.endswith("ed") and len(tok) > 5:
            tok = tok[:-2]
        tok = SYNONYMS.get(tok, tok)
        if len(tok) < 2 or tok in STOPWORDS:
            continue
        weight = 1.0 + 0.5 * max(0, len(tok) - 4)
        out[tok] = max(out.get(tok, 0.0), weight)
    return out


def lexical_score(a: Any, b: Any) -> float:
    """Length-weighted Jaccard over content tokens (0..1).

    Lambi/distinctive tokens (france, uninstall, database) ka weight zyada
    hota hai, is liye "capital of france" vs "capital of spain" bara gap deta
    hai — jo pure vector cosine se alag nahi ho raha tha.
    """
    left, right = content_tokens(a), content_tokens(b)
    if not left or not right:
        return 0.0
    inter = sum(min(w, right[t]) for t, w in left.items() if t in right)
    union = sum(left.values()) + sum(right.values()) - inter
    return round(inter / union, 6) if union > 0 else 0.0


def _cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na <= 0.0 or nb <= 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def similarity_score(a: Any, b: Any,
                     dim: Optional[int] = None) -> Dict[str, float]:
    """Combined evaluator: 65% lexical + 35% vector cosine."""
    lex = lexical_score(a, b)
    cos = _cosine(embed(a, dim), embed(b, dim))
    return {"score": round(SIM_LEX_WEIGHT * lex + SIM_COS_WEIGHT * cos, 6),
            "lexical": round(lex, 6), "cosine": round(cos, 6)}


def _check_ns(ns: Any) -> str:
    n = str(ns or "default").strip().casefold()
    if not n:
        n = "default"
    if len(n) > MAX_NS_LEN:
        raise ValueError(f"namespace too long (max {MAX_NS_LEN})")
    if any(c in n for c in "/\\\n\t\r"):
        raise ValueError("invalid namespace")
    return n


# ------------------------------------------------------------------ embedding
_WORD_RE = re.compile(r"[a-z0-9\u0600-\u06ff]+")


def tokenize(text: Any) -> List[str]:
    words = _WORD_RE.findall(normalize_prompt(text))
    if not words:
        return []
    feats = list(words)
    feats.extend(f"{a}_{b}" for a, b in zip(words, words[1:]))
    compact = "".join(words)
    if len(compact) >= 3:
        feats.extend(compact[i:i + 3] for i in range(len(compact) - 2))
    return feats


class HashingEmbedder:
    """Deterministic signed hashing embedder (words + bi-grams + char tri-grams).

    Koi model download nahi, koi network nahi, koi API key nahi. Ye `dim`-size
    vector deta hai jo L2-normalized hota hai, is liye cosine similarity
    seedha use ho sakti hai.
    """

    name = "hashing"

    def __init__(self, dim: int = EMBED_DIM_DEFAULT):
        self.dim = max(32, min(int(dim), 4096))

    def embed(self, text: Any) -> List[float]:
        vec = [0.0] * self.dim
        feats = tokenize(text)
        if not feats:
            return vec
        weights: Dict[str, float] = {}
        for feat in feats:
            w = 1.0
            if "_" in feat and len(feat) > 3:
                w = 0.65
            if len(feat) == 3 and not feat.isalnum():
                w = 0.45
            weights[feat] = weights.get(feat, 0.0) + w
        for feat, weight in weights.items():
            digest = hashlib.sha1(feat.encode("utf-8")).digest()
            bucket = int.from_bytes(digest[:4], "big") % self.dim
            sign = 1.0 if digest[4] & 1 else -1.0
            vec[bucket] += sign * (1.0 + math.log1p(weight))
        norm = math.sqrt(sum(v * v for v in vec))
        if norm <= 0.0:
            return vec
        return [v / norm for v in vec]


_EMBEDDERS: Dict[int, Any] = {}
_CUSTOM_EMBEDDER: Any = None
_EMBEDDER_LOCK = threading.RLock()


def get_embedder(dim: Optional[int] = None) -> Any:
    """Active embedder. Per-dim HashingEmbedder cache (custom overrides all)."""
    global _CUSTOM_EMBEDDER
    with _EMBEDDER_LOCK:
        if _CUSTOM_EMBEDDER is not None:
            return _CUSTOM_EMBEDDER
        d = max(32, min(int(dim or EMBED_DIM_DEFAULT), 4096))
        if d not in _EMBEDDERS:
            _EMBEDDERS[d] = HashingEmbedder(d)
        return _EMBEDDERS[d]


def set_embedder(embedder: Any) -> None:
    """Plug a custom embedder (must expose `.embed(text) -> list[float]`).

    `None` clears the override (default hashing embedder wapas aa jata hai).
    """
    global _CUSTOM_EMBEDDER
    if embedder is not None and not hasattr(embedder, "embed"):
        raise ValueError("embedder must expose .embed(text)")
    with _EMBEDDER_LOCK:
        _CUSTOM_EMBEDDER = embedder


def embed(text: Any, dim: Optional[int] = None) -> List[float]:
    return list(get_embedder(dim).embed(text))


# ------------------------------------------------------------------ backends
class _JsonBackend:
    """Whole-document JSON store with atomic replace (single writer)."""

    kind = "json"

    def __init__(self, path: Path):
        self.path = Path(path)

    def load(self) -> Dict[str, Any]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("state is not an object")
            return data
        except Exception:
            return {}

    def save(self, payload: Dict[str, Any]) -> str:
        _atomic_write(self.path, json.dumps(payload, ensure_ascii=False))
        return str(self.path)

    def info(self) -> Dict[str, Any]:
        size = self.path.stat().st_size if self.path.exists() else 0
        return {"kind": self.kind, "path": str(self.path), "bytes": size}


class _SqliteBackend:
    """Row-per-entry SQLite store (WAL, one transaction per save)."""

    kind = "sqlite"

    def __init__(self, path: Path):
        p = Path(path)
        if p.suffix.lower() not in (".db", ".sqlite", ".sqlite3"):
            p = p.with_suffix(".sqlite")
        self.path = p
        self._ensure()

    def _connect(self) -> sqlite3.Connection:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.path), timeout=15.0,
                               isolation_level=None)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn

    @contextmanager
    def _session(self):
        conn = self._connect()
        try:
            yield conn
        finally:
            conn.close()

    def _ensure(self) -> None:
        with self._session() as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS entries ("
                "key TEXT PRIMARY KEY, ns TEXT NOT NULL, scope TEXT NOT NULL,"
                " created REAL NOT NULL, payload TEXT NOT NULL)")
            conn.execute("CREATE INDEX IF NOT EXISTS ix_entries_ns "
                         "ON entries(ns)")
            conn.execute("CREATE TABLE IF NOT EXISTS meta ("
                         "name TEXT PRIMARY KEY, payload TEXT NOT NULL)")

    def load(self) -> Dict[str, Any]:
        try:
            with self._session() as conn:
                rows = conn.execute(
                    "SELECT payload FROM entries").fetchall()
                meta = conn.execute(
                    "SELECT name, payload FROM meta").fetchall()
        except Exception:
            return {}
        entries: Dict[str, Any] = {}
        for (raw,) in rows:
            try:
                blob = json.loads(raw)
            except Exception:
                continue
            if isinstance(blob, dict) and blob.get("key"):
                entries[str(blob["key"])] = blob
        out: Dict[str, Any] = {"entries": entries}
        for name, raw in meta:
            try:
                out[str(name)] = json.loads(raw)
            except Exception:
                continue
        return out

    def save(self, payload: Dict[str, Any]) -> str:
        entries = payload.get("entries") or {}
        with self._session() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                keep: List[str] = []
                for key, blob in entries.items():
                    keep.append(str(key))
                    conn.execute(
                        "INSERT INTO entries(key, ns, scope, created, payload)"
                        " VALUES(?,?,?,?,?) ON CONFLICT(key) DO UPDATE SET"
                        " ns=excluded.ns, scope=excluded.scope,"
                        " created=excluded.created, payload=excluded.payload",
                        (str(key), str(blob.get("ns") or "default"),
                         str(blob.get("scope") or ""),
                         float(blob.get("created") or 0.0),
                         json.dumps(blob, ensure_ascii=False)))
                if keep:
                    marks = ",".join("?" for _ in keep)
                    conn.execute(
                        f"DELETE FROM entries WHERE key NOT IN ({marks})", keep)
                else:
                    conn.execute("DELETE FROM entries")
                for name in ("namespaces", "stats", "ns_stats", "config"):
                    conn.execute(
                        "INSERT INTO meta(name, payload) VALUES(?,?)"
                        " ON CONFLICT(name) DO UPDATE SET payload=excluded.payload",
                        (name, json.dumps(payload.get(name) or {},
                                          ensure_ascii=False)))
                conn.execute("COMMIT")
            except Exception:
                conn.execute("ROLLBACK")
                raise
        return str(self.path)

    def info(self) -> Dict[str, Any]:
        size = self.path.stat().st_size if self.path.exists() else 0
        return {"kind": self.kind, "path": str(self.path), "bytes": size}


def make_backend(kind: str, path: Path):
    k = str(kind or "json").strip().casefold()
    if k not in BACKENDS:
        raise ValueError(f"unknown backend: {kind}")
    return _SqliteBackend(path) if k == "sqlite" else _JsonBackend(path)


# --------------------------------------------------------------------- helpers
def _blank_stats() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for key in _STAT_KEYS:
        out[key] = 0.0 if key in ("saved_cost", "saved_ms") else 0
    return out


def _blank_ns_stats() -> Dict[str, Any]:
    return {"lookups": 0, "hits": 0, "misses": 0, "saved_tokens": 0,
            "saved_cost": 0.0}


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _is_expired(entry: Dict[str, Any], now: float) -> bool:
    expires = _num(entry.get("expires"), 0.0)
    return expires > 0.0 and now >= expires


def _entry_size(entry: Dict[str, Any]) -> int:
    return (len(str(entry.get("response") or ""))
            + len(str(entry.get("prompt_norm") or ""))
            + len(str(entry.get("prompt_preview") or "")) + 160)


def _slim(entry: Dict[str, Any], limit: int = 4000) -> Dict[str, Any]:
    return {
        "key": entry.get("key", ""),
        "ns": entry.get("ns", ""),
        "model": entry.get("model", ""),
        "prompt_preview": entry.get("prompt_preview", ""),
        "response": str(entry.get("response") or "")[:limit],
        "response_chars": len(str(entry.get("response") or "")),
        "hits": int(_num(entry.get("hits"))),
        "tokens_in": int(_num(entry.get("tokens_in"))),
        "tokens_out": int(_num(entry.get("tokens_out"))),
        "cost": round(_num(entry.get("cost")), 8),
        "ttl": _num(entry.get("ttl")),
        "created": _iso(entry.get("created")),
        "last_hit": _iso(entry.get("last_hit")),
        "expires": _iso(entry.get("expires")),
        "meta": entry.get("meta") or {},
    }


# ----------------------------------------------------------------------- cache
class GptCache:
    """Semantic cache: exact key + embedding similarity, scoped per model/params."""

    def __init__(self, path: Optional[Any] = None, backend: Optional[str] = None,
                 dim: Optional[int] = None, max_entries: Optional[int] = None,
                 max_bytes: Optional[int] = None, policy: Optional[str] = None,
                 threshold: Optional[float] = None,
                 clock: Optional[Callable[[], float]] = None):
        self.path = Path(path) if path else state_path()
        kind = (backend or os.environ.get("OKTIMAS_GPTCACHE_BACKEND")
                or "json").strip().casefold()
        self.backend = make_backend(kind, self.path)
        self.dim = max(32, min(int(dim or EMBED_DIM_DEFAULT), 4096))
        pol = str(policy or "lru").strip().casefold()
        if pol not in POLICIES:
            raise ValueError(f"unknown policy: {policy}")
        self.defaults: Dict[str, Any] = {
            "threshold": THRESHOLD_DEFAULT if threshold is None
                         else _clamp_threshold(threshold),
            "ttl": 0.0,
            "policy": pol,
            "eval_mode": "hybrid",
            "max_entries": int(max_entries or MAX_ENTRIES_DEFAULT),
            "max_bytes": int(max_bytes or MAX_BYTES_DEFAULT),
            "sliding": True,
        }
        self._clock = clock or time.time
        self._lock = threading.RLock()
        self.entries: Dict[str, Dict[str, Any]] = {}
        self.namespaces: Dict[str, Dict[str, Any]] = {}
        self.ns_stats: Dict[str, Dict[str, Any]] = {}
        self.stats: Dict[str, Any] = _blank_stats()
        self._indexes: Dict[str, IndexFlat] = {}
        self._dirty = False
        self._last_save = 0.0
        self.auto_persist = True
        self._ns_keys: Dict[str, set] = {}
        self._ns_bytes: Dict[str, int] = {}
        self._tok_index: Dict[str, Dict[str, set]] = {}
        self.load()

    # ---- persistence -------------------------------------------------
    def load(self) -> "GptCache":
        with self._lock:
            raw = self.backend.load() or {}
            entries = raw.get("entries") or {}
            self.entries = {}
            for key, blob in entries.items():
                if not isinstance(blob, dict) or not blob.get("key"):
                    continue
                entry = dict(blob)
                entry["key"] = str(entry.get("key") or key)
                entry["ns"] = _check_ns(entry.get("ns"))
                entry["size"] = int(_num(entry.get("size"), 0)) or \
                    _entry_size(entry)
                self.entries[entry["key"]] = entry
            self.namespaces = {
                _check_ns(n): dict(v) for n, v in
                (raw.get("namespaces") or {}).items() if isinstance(v, dict)}
            stats = _blank_stats()
            for key, value in (raw.get("stats") or {}).items():
                if key in stats:
                    stats[key] = value
            self.stats = stats
            self.ns_stats = {
                _check_ns(n): {**_blank_ns_stats(), **(v or {})}
                for n, v in (raw.get("ns_stats") or {}).items()
                if isinstance(v, dict)}
            self._ns_keys = {}
            self._ns_bytes = {}
            self._tok_index = {}
            for entry in self.entries.values():
                ns = str(entry.get("ns") or "default")
                self._ns_keys.setdefault(ns, set()).add(entry["key"])
                self._ns_bytes[ns] = (self._ns_bytes.get(ns, 0)
                                      + int(_num(entry.get("size"))))
                toks = entry.get("tokens")
                if not isinstance(toks, list):
                    toks = sorted(content_tokens(
                        entry.get("prompt_norm")
                        or entry.get("prompt_preview") or ""))[:64]
                    entry["tokens"] = toks
                bucket = self._tok_index.setdefault(
                    str(entry.get("scope") or ""), {})
                for tok in toks:
                    bucket.setdefault(str(tok), set()).add(entry["key"])
            self._reindex()
            self._dirty = False
        return self

    def _payload(self) -> Dict[str, Any]:
        return {
            "version": VERSION,
            "license": LICENSE,
            "source": SOURCE,
            "config": {"dim": self.dim, "defaults": self.defaults},
            "entries": self.entries,
            "namespaces": self.namespaces,
            "stats": self.stats,
            "ns_stats": self.ns_stats,
        }

    def save(self) -> str:
        with self._lock:
            path = self.backend.save(self._payload())
            self._dirty = False
            self._last_save = time.time()
        return str(path)

    def _persist(self, force: bool = False) -> None:
        """Throttled durability: cache is derived data, `save()` forces a flush."""
        if not force and (not self._dirty or not self.auto_persist):
            return
        if force or (time.time() - self._last_save) >= SAVE_THROTTLE_S:
            try:
                self.save()
            except Exception:
                self.stats["errors"] = int(_num(self.stats["errors"])) + 1

    def flush(self) -> str:
        """Force a durable write (bench/tests/shutdown ke liye)."""
        with self._lock:
            return self.save()

    # ---- vector index ------------------------------------------------
    def _index_for(self, scope: str) -> IndexFlat:
        idx = self._indexes.get(scope)
        if idx is None:
            idx = IndexFlat(self.dim, "cosine")
            self._indexes[scope] = idx
        return idx

    def _reindex(self) -> None:
        self._indexes = {}
        for entry in self.entries.values():
            vec = entry.get("vector") or []
            if len(vec) != self.dim:
                continue
            self._index_for(str(entry.get("scope") or "")).add(
                [list(vec)], [entry["key"]],
                [{"ns": entry.get("ns") or "default"}])

    # ---- namespaces ---------------------------------------------------
    def conf(self, ns: str) -> Dict[str, Any]:
        base = dict(self.defaults)
        base.update(self.namespaces.get(_check_ns(ns)) or {})
        return base

    def configure(self, ns: str, **opts: Any) -> Dict[str, Any]:
        name = _check_ns(ns)
        allowed = {"threshold", "ttl", "policy", "eval_mode", "max_entries",
                   "max_bytes", "sliding"}
        unknown = [k for k in opts if k not in allowed]
        if unknown:
            raise ValueError(f"unknown option(s): {', '.join(sorted(unknown))}")
        conf = dict(self.namespaces.get(name) or {})
        for key, value in opts.items():
            if key == "threshold":
                conf[key] = _clamp_threshold(value)
            elif key == "ttl":
                ttl = _num(value)
                if ttl < 0:
                    raise ValueError("ttl must be >= 0")
                conf[key] = ttl
            elif key == "policy":
                pol = str(value).strip().casefold()
                if pol not in POLICIES:
                    raise ValueError(f"unknown policy: {value}")
                conf[key] = pol
            elif key == "eval_mode":
                mode = str(value).strip().casefold()
                if mode not in EVAL_MODES:
                    raise ValueError(f"unknown eval_mode: {value}")
                conf[key] = mode
            elif key in ("max_entries", "max_bytes"):
                num = int(value)
                if num < 0:
                    raise ValueError(f"{key} must be >= 0")
                conf[key] = num
            elif key == "sliding":
                conf[key] = bool(value)
        with self._lock:
            self.namespaces[name] = conf
            self._dirty = True
            self.save()
        audit("configure", ns=name, options={k: conf[k] for k in opts})
        return {"ok": True, "ns": name, "config": self.conf(name)}

    # ---- write -------------------------------------------------------
    def put(self, prompt: Any, response: Any, model: str = "",
            system: str = "", params: Any = None, ns: str = "default",
            ttl: Optional[float] = None, tokens_in: int = 0,
            tokens_out: int = 0, cost: float = 0.0,
            meta: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        name = _check_ns(ns)
        norm = normalize_prompt(prompt)
        if not norm:
            raise ValueError("empty prompt")
        if len(norm) > MAX_TEXT:
            raise ValueError(f"prompt too long (max {MAX_TEXT})")
        text = "" if response is None else str(response)
        if len(text) > MAX_RESPONSE:
            raise ValueError(f"response too long (max {MAX_RESPONSE})")
        conf = self.conf(name)
        ttl_val = _num(conf["ttl"]) if ttl is None else _num(ttl)
        if ttl_val < 0:
            raise ValueError("ttl must be >= 0")
        scope = scope_key(name, model, system, params)
        key = cache_key(scope, norm)
        vector = [round(v, 5) for v in embed(norm, self.dim)]
        now = self._clock()
        with self._lock:
            existing = self.entries.get(key)
            entry = {
                "key": key,
                "scope": scope,
                "ns": name,
                "model": str(model or "")[:80],
                "prompt_preview": mask_secrets(norm)[:200],
                "prompt_norm": mask_secrets(norm)[:MAX_TEXT],
                "prompt_hash": _sha(norm)[:32],
                "response": text,
                "tokens_in": max(0, int(tokens_in or 0)),
                "tokens_out": max(0, int(tokens_out or 0)),
                "cost": max(0.0, _num(cost)),
                "created": _num(existing.get("created"), now) if existing
                           else now,
                "last_hit": _num(existing.get("last_hit"), 0.0) if existing
                            else 0.0,
                "hits": int(_num(existing.get("hits"))) if existing else 0,
                "ttl": ttl_val,
                "expires": (now + ttl_val) if ttl_val > 0 else 0.0,
                "meta": dict(meta or {}),
                "vector": vector,
            }
            entry["tokens"] = sorted(content_tokens(entry["prompt_norm"]))[:64]
            entry["size"] = _entry_size(entry)
            prev_size = int(_num((existing or {}).get("size")))
            old_tokens = (existing or {}).get("tokens") or []
            self.entries[key] = entry
            bucket = self._tok_index.setdefault(scope, {})
            for tok in old_tokens:
                if tok not in entry["tokens"]:
                    held = bucket.get(str(tok))
                    if held is not None:
                        held.discard(key)
            for tok in entry["tokens"]:
                bucket.setdefault(str(tok), set()).add(key)
            self._ns_keys.setdefault(name, set()).add(key)
            self._ns_bytes[name] = (self._ns_bytes.get(name, 0) - prev_size
                                    + int(entry["size"]))
            self._index_for(scope).add([vector], [key], [{"ns": name}])
            self.stats["puts"] = int(_num(self.stats["puts"])) + 1
            self._dirty = True
            evicted = self._evict_locked(name)
            self._persist()
        audit("put", ns=name, key=key[:16], chars=len(text),
              tokens=int(entry["tokens_in"]) + int(entry["tokens_out"]),
              evicted=evicted)
        return {"ok": True, "key": key, "scope": scope, "ns": name,
                "evicted": evicted, "entries": len(self.entries)}

    def put_many(self, pairs: Sequence[Any], model: str = "", system: str = "",
                 params: Any = None, ns: str = "default",
                 ttl: Optional[float] = None) -> Dict[str, Any]:
        """pairs: list of (prompt, response) or dicts with prompt/response."""
        added = 0
        for item in pairs or []:
            if isinstance(item, dict):
                prompt = item.get("prompt", "")
                response = item.get("response", "")
                extra = item
            else:
                prompt, response = (list(item) + ["", ""])[:2]
                extra = {}
            self.put(prompt, response, model=str(extra.get("model", model)),
                     system=str(extra.get("system", system)),
                     params=extra.get("params", params), ns=ns, ttl=ttl,
                     tokens_in=int(_num(extra.get("tokens_in"))),
                     tokens_out=int(_num(extra.get("tokens_out"))),
                     cost=_num(extra.get("cost")))
            added += 1
        return {"ok": True, "added": added, "ns": _check_ns(ns)}

    def warm(self, items: Any, model: str = "", system: str = "",
             params: Any = None, ns: str = "default",
             ttl: Optional[float] = None) -> Dict[str, Any]:
        """Bulk prefill (offline warm-up) from list / dict / JSON text."""
        data = items
        if isinstance(items, (str, bytes)):
            data = json.loads(items)
        if isinstance(data, dict):
            data = data.get("entries") or data.get("pairs") or []
        out = self.put_many(list(data or []), model=model, system=system,
                            params=params, ns=ns, ttl=ttl)
        out["warmed"] = out.get("added", 0)
        audit("warm", ns=_check_ns(ns), warmed=out["warmed"])
        return out

    # ---- read --------------------------------------------------------
    def lookup(self, prompt: Any, model: str = "", system: str = "",
               params: Any = None, ns: str = "default",
               threshold: Optional[float] = None) -> Dict[str, Any]:
        name = _check_ns(ns)
        conf = self.conf(name)
        norm = normalize_prompt(prompt)
        if not norm:
            raise ValueError("empty prompt")
        scope = scope_key(name, model, system, params)
        key = cache_key(scope, norm)
        thr = (_clamp_threshold(conf["threshold"]) if threshold is None
               else _clamp_threshold(threshold))
        mode = str(conf["eval_mode"])
        started = time.perf_counter()
        now = self._clock()
        entry: Optional[Dict[str, Any]] = None
        match = "miss"
        similarity = 0.0
        with self._lock:
            found = self.entries.get(key)
            if found is not None:
                if _is_expired(found, now):
                    self._drop_locked(key)
                    self.stats["expired"] = int(_num(self.stats["expired"])) + 1
                else:
                    entry, match, similarity = found, "exact", 1.0
            if entry is None and mode in ("hybrid", "semantic"):
                vec = embed(norm, self.dim)
                best: Optional[Tuple[float, Dict[str, Any]]] = None
                for cand in self._candidates_locked(norm, vec, scope, name):
                    cand_key = cand["key"]
                    if _is_expired(cand, now):
                        self._drop_locked(cand_key)
                        self.stats["expired"] = int(
                            _num(self.stats["expired"])) + 1
                        continue
                    cand_text = str(cand.get("prompt_norm")
                                    or cand.get("prompt_preview") or "")
                    if not cand_text:
                        continue
                    combined = (SIM_LEX_WEIGHT * lexical_score(norm, cand_text)
                                + SIM_COS_WEIGHT
                                * _cosine(vec, cand.get("vector") or []))
                    if combined >= thr and (best is None
                                            or combined > best[0]):
                        best = (combined, cand)
                if best is not None:
                    entry, match, similarity = best[1], "semantic", best[0]
            latency = (time.perf_counter() - started) * 1000.0
            stats = self.ns_stats.setdefault(name, _blank_ns_stats())
            self.stats["lookups"] = int(_num(self.stats["lookups"])) + 1
            stats["lookups"] = int(_num(stats["lookups"])) + 1
            if entry is None:
                self.stats["misses"] = int(_num(self.stats["misses"])) + 1
                stats["misses"] = int(_num(stats["misses"])) + 1
                self._dirty = True
                self._persist()
                result = {"hit": False, "match": "miss", "similarity": 0.0,
                          "threshold": thr, "latency_ms": round(latency, 3),
                          "entry": None, "key": key}
            else:
                entry["hits"] = int(_num(entry.get("hits"))) + 1
                entry["last_hit"] = now
                ttl_val = _num(entry.get("ttl"), 0.0)
                if ttl_val > 0 and bool(conf.get("sliding")):
                    entry["expires"] = now + ttl_val
                saved_tokens = (int(_num(entry.get("tokens_in")))
                                + int(_num(entry.get("tokens_out"))))
                saved_cost = _num(entry.get("cost"))
                self.stats["saved_tokens"] = (int(_num(self.stats["saved_tokens"]))
                                              + saved_tokens)
                self.stats["saved_cost"] = round(
                    _num(self.stats["saved_cost"]) + saved_cost, 10)
                self.stats["saved_ms"] = round(
                    _num(self.stats["saved_ms"])
                    + _num(conf.get("assumed_llm_ms"), ASSUMED_LLM_MS_DEFAULT), 3)
                stats["saved_tokens"] = (int(_num(stats["saved_tokens"]))
                                         + saved_tokens)
                stats["saved_cost"] = round(
                    _num(stats["saved_cost"]) + saved_cost, 10)
                if match == "exact":
                    self.stats["hits_exact"] = int(
                        _num(self.stats["hits_exact"])) + 1
                else:
                    self.stats["hits_semantic"] = int(
                        _num(self.stats["hits_semantic"])) + 1
                stats["hits"] = int(_num(stats["hits"])) + 1
                self._dirty = True
                self._persist()
                result = {"hit": True, "match": match,
                          "similarity": round(similarity, 6),
                          "threshold": thr, "latency_ms": round(latency, 3),
                          "entry": _slim(entry), "key": entry["key"]}
        if result["hit"]:
            audit("hit", ns=name, match=match, similarity=result["similarity"],
                  key=str(result["key"])[:16])
        else:
            audit("miss", ns=name, key=key[:16])
        return result

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            entry = self.entries.get(str(key or ""))
            if entry is None:
                return None
            if _is_expired(entry, self._clock()):
                self._drop_locked(entry["key"])
                self.save()
                return None
            return _slim(entry)

    def search(self, prompt: Any, ns: str = "default", k: int = 5,
               model: str = "", system: str = "", params: Any = None
               ) -> List[Dict[str, Any]]:
        """Vector-only nearest cached prompts (diagnostics, no hit accounting)."""
        name = _check_ns(ns)
        norm = normalize_prompt(prompt)
        if not norm:
            raise ValueError("empty prompt")
        scope = scope_key(name, model, system, params)
        with self._lock:
            idx = self._indexes.get(scope)
            if idx is None or len(idx) == 0:
                return []
            rows = idx.search(embed(norm, self.dim),
                              max(1, min(int(k or 5), 50)), {"ns": name})
            out = []
            for key, sim in rows:
                entry = self.entries.get(key)
                if entry is None:
                    continue
                out.append({"key": key, "similarity": round(float(sim), 6),
                            "prompt_preview": entry.get("prompt_preview", ""),
                            "hits": int(_num(entry.get("hits")))})
            return out

    def list_entries(self, ns: str = "", limit: int = 50) -> List[Dict[str, Any]]:
        name = _check_ns(ns) if str(ns or "").strip() else ""
        with self._lock:
            rows = [e for e in self.entries.values()
                    if not name or e.get("ns") == name]
            rows.sort(key=lambda e: _num(e.get("created")), reverse=True)
            return [_slim(e, 400) for e in
                    rows[:max(1, min(int(limit or 50), 500))]]

    # ---- delete / evict ---------------------------------------------
    def _drop_locked(self, key: str) -> bool:
        entry = self.entries.pop(str(key or ""), None)
        if entry is None:
            return False
        idx = self._indexes.get(str(entry.get("scope") or ""))
        if idx is not None:
            idx.remove([entry["key"]])
        ns = str(entry.get("ns") or "default")
        bucket = self._tok_index.get(str(entry.get("scope") or "")) or {}
        for tok in (entry.get("tokens") or []):
            held = bucket.get(str(tok))
            if held is not None:
                held.discard(entry["key"])
        self._ns_keys.get(ns, set()).discard(entry["key"])
        self._ns_bytes[ns] = max(0, self._ns_bytes.get(ns, 0)
                                 - int(_num(entry.get("size"))))
        self._dirty = True
        return True

    def delete(self, key: str) -> bool:
        with self._lock:
            ok = self._drop_locked(key)
            if ok:
                self.stats["deletes"] = int(_num(self.stats["deletes"])) + 1
                self.save()
        if ok:
            audit("delete", key=str(key)[:16])
        return ok

    def clear(self, ns: str = "", confirm: bool = False) -> Dict[str, Any]:
        if not confirm:
            return {"ok": False, "error": "confirm required (data deletion)",
                    "deleted": 0}
        name = _check_ns(ns) if str(ns or "").strip() else ""
        with self._lock:
            keys = [k for k, e in self.entries.items()
                    if not name or e.get("ns") == name]
            for key in keys:
                self._drop_locked(key)
            if name:
                self.ns_stats.pop(name, None)
            else:
                self.ns_stats = {}
            self.stats["clears"] = int(_num(self.stats["clears"])) + 1
            self.save()
        audit("clear", ns=name or "*", deleted=len(keys), confirm=True)
        return {"ok": True, "deleted": len(keys), "ns": name or "*"}

    def _candidates_locked(self, norm: str, vec: List[float], scope: str,
                           ns: str, limit: int = 60
                           ) -> List[Dict[str, Any]]:
        """Token inverted-index candidates (+ vector fallback for typos)."""
        bucket = self._tok_index.get(scope) or {}
        counts: Dict[str, int] = {}
        for tok in content_tokens(norm):
            for key in bucket.get(tok, ()):
                counts[key] = counts.get(key, 0) + 1
        ranked = sorted(counts, key=lambda k: (-counts[k], k))[:limit]
        out = [self.entries[k] for k in ranked if k in self.entries]
        if len(out) < 3:
            idx = self._indexes.get(scope)
            if idx is not None and len(idx) > 0:
                seen = {e["key"] for e in out}
                for key, _sim in idx.search(vec, 5, {"ns": ns}):
                    if key in seen or key not in self.entries:
                        continue
                    out.append(self.entries[key])
                    seen.add(key)
        return out

    def _policy_victim(self, items: List[Dict[str, Any]], policy: str
                       ) -> Dict[str, Any]:
        if policy == "lfu":
            return min(items, key=lambda e: (int(_num(e.get("hits"))),
                                             _num(e.get("last_hit")),
                                             _num(e.get("created"))))
        if policy == "fifo":
            return min(items, key=lambda e: (_num(e.get("created")),
                                             str(e.get("key"))))
        if policy == "ttl":
            def soonest(e: Dict[str, Any]) -> float:
                expires = _num(e.get("expires"), 0.0)
                return expires if expires > 0 else float("inf")
            return min(items, key=lambda e: (soonest(e),
                                             _num(e.get("last_hit")),
                                             str(e.get("key"))))
        return min(items, key=lambda e: (_num(e.get("last_hit")),
                                         _num(e.get("created")),
                                         str(e.get("key"))))

    def _evict_locked(self, ns: str) -> int:
        """Drop expired, then policy victims until caps hold for `ns`."""
        conf = self.conf(ns)
        policy = str(conf.get("policy") or "lru")
        limit = int(_num(conf.get("max_entries"), MAX_ENTRIES_DEFAULT))
        max_bytes = int(_num(conf.get("max_bytes"), MAX_BYTES_DEFAULT))
        if (len(self._ns_keys.get(ns) or ()) <= limit
                and self._ns_bytes.get(ns, 0) <= max_bytes):
            return 0
        now = self._clock()
        removed = 0
        items = [self.entries[k] for k in list(self._ns_keys.get(ns) or ())
                 if k in self.entries]
        for entry in list(items):
            if _is_expired(entry, now):
                self._drop_locked(entry["key"])
                self.stats["expired"] = int(_num(self.stats["expired"])) + 1
                items.remove(entry)
                removed += 1
        total_bytes = self._ns_bytes.get(ns, 0)
        while items and (len(items) > limit or total_bytes > max_bytes):
            victim = self._policy_victim(items, policy)
            total_bytes -= int(_num(victim.get("size")))
            items.remove(victim)
            if self._drop_locked(victim["key"]):
                self.stats["evictions"] = int(
                    _num(self.stats["evictions"])) + 1
                removed += 1
        return removed

    def evict(self, ns: str = "", force: bool = False) -> Dict[str, Any]:
        """Policy-based cleanup. `force=True` drops expired entries everywhere."""
        with self._lock:
            targets = ([_check_ns(ns)] if str(ns or "").strip()
                       else sorted({e.get("ns") or "default"
                                    for e in self.entries.values()}))
            removed = 0
            for name in targets:
                if force:
                    now = self._clock()
                    for entry in [e for e in self.entries.values()
                                  if e.get("ns") == name]:
                        if _is_expired(entry, now):
                            if self._drop_locked(entry["key"]):
                                removed += 1
                                self.stats["expired"] = int(
                                    _num(self.stats["expired"])) + 1
                removed += self._evict_locked(name)
            self.save()
        audit("evict", ns=ns or "*", removed=removed, force=bool(force))
        return {"ok": True, "removed": removed, "entries": len(self.entries)}

    # ---- stats -------------------------------------------------------
    def stats_view(self) -> Dict[str, Any]:
        with self._lock:
            lookups = int(_num(self.stats["lookups"]))
            hits = (int(_num(self.stats["hits_exact"]))
                    + int(_num(self.stats["hits_semantic"])))
            out = {
                "version": VERSION,
                "license": LICENSE,
                "source": SOURCE,
                "backend": self.backend.info(),
                "entries": len(self.entries),
                "bytes": sum(int(v) for v in self._ns_bytes.values()),
                "namespaces": {
                    name: {**self.conf(name),
                           "entries": sum(1 for e in self.entries.values()
                                          if e.get("ns") == name),
                           **self.ns_stats.get(name, _blank_ns_stats())}
                    for name in sorted({e.get("ns") or "default"
                                        for e in self.entries.values()}
                                       | set(self.namespaces)
                                       | set(self.ns_stats))},
                "stats": dict(self.stats),
                "hit_rate": round(hits / lookups, 4) if lookups else 0.0,
                "exact_rate": round(int(_num(self.stats["hits_exact"]))
                                    / lookups, 4) if lookups else 0.0,
                "semantic_rate": round(int(_num(self.stats["hits_semantic"]))
                                       / lookups, 4) if lookups else 0.0,
                "saved_tokens": int(_num(self.stats["saved_tokens"])),
                "saved_cost": round(_num(self.stats["saved_cost"]), 8),
                "saved_seconds": round(_num(self.stats["saved_ms"]) / 1000.0, 3),
            }
            return out

    def export_ns(self, ns: str = "", include_vectors: bool = False
                  ) -> Dict[str, Any]:
        name = _check_ns(ns) if str(ns or "").strip() else ""
        with self._lock:
            rows = []
            for entry in self.entries.values():
                if name and entry.get("ns") != name:
                    continue
                blob = dict(entry)
                if not include_vectors:
                    blob.pop("vector", None)
                rows.append(blob)
        return {"version": VERSION, "license": LICENSE, "ns": name or "*",
                "count": len(rows), "entries": rows}

    def import_entries(self, payload: Any, ns: Optional[str] = None,
                       overwrite: bool = True) -> Dict[str, Any]:
        data = payload
        if isinstance(payload, str):
            data = json.loads(payload)
        rows = (data or {}).get("entries") if isinstance(data, dict) else None
        if not isinstance(rows, list):
            raise ValueError("payload must contain an 'entries' list")
        added = 0
        for row in rows:
            if not isinstance(row, dict):
                continue
            key = str(row.get("key") or "")
            if not overwrite and key in self.entries:
                continue
            prompt = str(row.get("prompt_preview") or row.get("prompt") or "")
            if not prompt:
                continue
            self.put(prompt, row.get("response", ""),
                     model=str(row.get("model") or ""),
                     ns=str(ns or row.get("ns") or "default"),
                     ttl=_num(row.get("ttl"), 0.0),
                     tokens_in=int(_num(row.get("tokens_in"))),
                     tokens_out=int(_num(row.get("tokens_out"))),
                     cost=_num(row.get("cost")), meta=row.get("meta") or {})
            added += 1
        return {"ok": True, "imported": added}


def _clamp_threshold(value: Any) -> float:
    num = _num(value, THRESHOLD_DEFAULT)
    if num > 1.0:
        num = num / 100.0 if num <= 100.0 else THRESHOLD_MAX
    return round(min(max(num, THRESHOLD_MIN), THRESHOLD_MAX), 4)


# --------------------------------------------------------------------- facade
_CACHE: Optional[GptCache] = None


def get_cache() -> GptCache:
    global _CACHE
    with LOCK:
        if _CACHE is None:
            _CACHE = GptCache()
        return _CACHE


def reset_cache(cache: Optional[GptCache] = None) -> GptCache:
    global _CACHE
    with LOCK:
        _CACHE = cache if cache is not None else GptCache()
        return _CACHE


def put(prompt: Any, response: Any, **kwargs: Any) -> Dict[str, Any]:
    return get_cache().put(prompt, response, **kwargs)


def lookup(prompt: Any, **kwargs: Any) -> Dict[str, Any]:
    return get_cache().lookup(prompt, **kwargs)


def stats() -> Dict[str, Any]:
    return get_cache().stats_view()


def cached_call(llm_fn: Callable[[str], Any], prompt: str, *,
                model: str = "", system: str = "", params: Any = None,
                ns: str = "default", ttl: Optional[float] = None,
                tokens_in: int = 0, tokens_out: int = 0, cost: float = 0.0,
                threshold: Optional[float] = None,
                meta: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Cache-first call wrapper. `llm_fn` aap dete ho — koi network khud nahi."""
    cache = get_cache()
    hit = cache.lookup(prompt, model=model, system=system, params=params,
                       ns=ns, threshold=threshold)
    if hit["hit"] and hit.get("entry"):
        return {"response": hit["entry"]["response"], "cached": True,
                "match": hit["match"], "similarity": hit["similarity"],
                "key": hit["entry"]["key"], "latency_ms": hit["latency_ms"]}
    fresh = llm_fn(prompt)
    if fresh is None:
        raise ValueError("llm_fn returned None")
    text = str(fresh)
    rec = cache.put(prompt, text, model=model, system=system, params=params,
                    ns=ns, ttl=ttl, tokens_in=tokens_in, tokens_out=tokens_out,
                    cost=cost, meta=meta)
    return {"response": text, "cached": False, "match": "miss",
            "similarity": 0.0, "key": rec["key"], "latency_ms": 0.0}


# ----------------------------------------------------------------------- demo
_PARAPHRASES = (
    ("how do i reset my password",
     "how can i reset my password"),
    ("what is the capital of france",
     "which city is the capital of france"),
    ("explain vector databases in simple words",
     "explain vector database in simple words"),
    ("write a python function to reverse a string",
     "write python code to reverse a string"),
    ("how to install docker on windows",
     "how do i install docker on windows"),
    ("summarize this article for me",
     "summarise this article for me"),
    ("what is the weather in karachi today",
     "what's the weather in karachi today"),
    ("list the best practices for api security",
     "best practices for api security"),
)

_DISTRACTORS = (
    ("what is the capital of france", "what is the capital of spain"),
    ("how do i reset my password", "how do i change my password"),
    ("explain vector databases in simple words",
     "explain graph databases in simple words"),
    ("write a python function to reverse a string",
     "write a python function to sort a list"),
    ("how to install docker on windows",
     "how to uninstall docker on windows"),
    ("summarize this article for me", "translate this article for me"),
    ("what is the weather in karachi today",
     "what is the weather in lahore today"),
    ("list the best practices for api security",
     "list the best practices for database security"),
)


def demo(n: int = 0, threshold: Optional[float] = None) -> Dict[str, Any]:
    """Measured behaviour on a synthetic fixture (no network, no LLM)."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        cache = GptCache(path=root / "demo.json", backend="json",
                         clock=lambda: 1_700_000_000.0)
        thr = _clamp_threshold(cache.conf("default")["threshold"]
                              if threshold is None else threshold)
        cache.configure("demo", threshold=thr, eval_mode="hybrid")
        for i, (a, b) in enumerate(_PARAPHRASES):
            cache.put(a, f"answer-{i}", model="demo-model", ns="demo",
                      tokens_in=40, tokens_out=60, cost=0.0006,
                      params={"temperature": 0.0})
        exact_hits = 0
        for i, (a, _b) in enumerate(_PARAPHRASES):
            res = cache.lookup(a, model="demo-model", ns="demo",
                               params={"temperature": 0.0})
            exact_hits += 1 if (res["hit"] and res["match"] == "exact"
                                and res["entry"]["response"] == f"answer-{i}") else 0
        sem_hits = 0
        for i, (_a, b) in enumerate(_PARAPHRASES):
            res = cache.lookup(b, model="demo-model", ns="demo",
                               params={"temperature": 0.0})
            sem_hits += 1 if (res["hit"] and res["match"] == "semantic"
                              and res["entry"]["response"] == f"answer-{i}") else 0
        # precision: distractors must NOT hit; unrelated ns/model/params must not
        false_hits = 0
        for i, (a, b) in enumerate(_DISTRACTORS):
            res = cache.lookup(b, model="demo-model", ns="demo",
                               params={"temperature": 0.0})
            if res["hit"] and res["entry"]["response"] == f"answer-{i}":
                false_hits += 1
        cross = 0
        for i, (a, _b) in enumerate(_PARAPHRASES):
            model_res = cache.lookup(a, model="other-model", ns="demo",
                                     params={"temperature": 0.0})
            temp_res = cache.lookup(a, model="demo-model", ns="demo",
                                    params={"temperature": 1.0})
            ns_res = cache.lookup(a, model="demo-model", ns="other-ns",
                                  params={"temperature": 0.0})
            cross += sum(1 for r in (model_res, temp_res, ns_res) if r["hit"])
        latency = 0.0
        probes = 20
        for _ in range(probes):
            t0 = time.perf_counter()
            cache.lookup("what is the weather in karachi today",
                         model="demo-model", ns="demo",
                         params={"temperature": 0.0})
            latency += (time.perf_counter() - t0) * 1000.0
        return {
            "version": VERSION,
            "threshold": thr,
            "entries": len(cache.entries),
            "exact_hit_rate": round(exact_hits / len(_PARAPHRASES), 4),
            "paraphrase_hit_rate": round(sem_hits / len(_PARAPHRASES), 4),
            "distractor_false_hits": false_hits,
            "isolation_leaks": cross,
            "avg_lookup_ms": round(latency / probes, 4),
            "dim": cache.dim,
            "backend": cache.backend.kind,
            "hit_rate": cache.stats_view()["hit_rate"],
        }


def bench(entries: int = 2000, probes: int = 200) -> Dict[str, Any]:
    """Lookup latency + hit-rate at `entries` scale (synthetic, measured)."""
    import tempfile
    n = max(10, min(int(entries or 2000), 50_000))
    probes = max(1, min(int(probes or 200), 5000))
    with tempfile.TemporaryDirectory() as tmp:
        cache = GptCache(path=Path(tmp) / "bench.json")
        cache.auto_persist = False        # write phase alag, read phase alag
        t0 = time.perf_counter()
        for i in range(n):
            cache.put(f"benchmark question number {i} about topic {i % 37}",
                      f"answer-{i}", model="bench", ns="bench",
                      tokens_in=20, tokens_out=30, cost=0.0003)
        build_ms = (time.perf_counter() - t0) * 1000.0
        flush_started = time.perf_counter()
        cache.flush()
        flush_ms = (time.perf_counter() - flush_started) * 1000.0
        t1 = time.perf_counter()
        exact = 0
        for i in range(probes):
            idx = i % n
            res = cache.lookup(f"benchmark question number {idx} about topic {idx % 37}",
                              model="bench", ns="bench")
            exact += 1 if res["hit"] else 0
        exact_ms = (time.perf_counter() - t1) * 1000.0
        t2 = time.perf_counter()
        for i in range(probes):
            cache.lookup(f"benchmark question number {i} about unknown topic",
                         model="bench", ns="bench")
        miss_ms = (time.perf_counter() - t2) * 1000.0
        return {"entries": n, "probes": probes,
                "build_ms": round(build_ms, 2),
                "flush_ms": round(flush_ms, 2),
                "exact_avg_ms": round(exact_ms / probes, 3),
                "miss_avg_ms": round(miss_ms / probes, 3),
                "exact_hit_rate": round(exact / probes, 4),
                "state_bytes": cache.backend.info()["bytes"]}


# --------------------------------------------------------------------- tool
def check_view() -> str:
    view = stats()
    return (f"🧠 GPTCACHE LAYER {VERSION} [{LICENSE}]\n"
            f"   entries={view['entries']} ns={len(view['namespaces'])} "
            f"hit_rate={view['hit_rate']} backend={view['backend']['kind']}\n"
            f"   saved_tokens={view['saved_tokens']} "
            f"saved_cost=${view['saved_cost']} saved_time={view['saved_seconds']}s\n"
            f"   {_USAGE}")


def tool_gptcache(op: str = "check", prompt: str = "", response: str = "",
                  model: str = "", system: str = "", params: str = "",
                  ns: str = "default", ttl: float = -1.0,
                  threshold: float = -1.0, tokens_in: int = 0,
                  tokens_out: int = 0, cost: float = 0.0, key: str = "",
                  options: str = "", confirm: bool = False, limit: int = 20,
                  payload: str = "", entries: int = 0) -> str:
    """Registry tool `gptcache` — never raises."""
    o = str(op or "check").strip().casefold()
    cache = get_cache()
    try:
        kw: Dict[str, Any] = {"model": model, "system": system, "ns": ns}
        if str(params or "").strip():
            kw["params"] = canon_params(params)
        if o in ("check", "status", "help"):
            return check_view()
        if o == "stats":
            return json.dumps(cache.stats_view(), indent=2,
                              ensure_ascii=False)[:12000]
        if o == "config":
            opts = canon_params(options) if str(options or "").strip() else {}
            res = cache.configure(ns, **opts)
            return "✅ " + json.dumps(res, ensure_ascii=False)
        if o == "put":
            extra: Dict[str, Any] = {}
            if str(payload or "").strip():
                data = json.loads(payload)
                if not isinstance(data, dict):
                    return "❌ payload must be a JSON object"
                extra = data
            res = cache.put(extra.get("prompt", prompt),
                            extra.get("response", response),
                            model=str(extra.get("model", model)),
                            system=str(extra.get("system", system)),
                            params=extra.get("params", kw.get("params")),
                            ns=str(extra.get("ns", ns)),
                            ttl=(None if float(ttl) < 0 else float(ttl)),
                            tokens_in=int(extra.get("tokens_in", tokens_in)),
                            tokens_out=int(extra.get("tokens_out", tokens_out)),
                            cost=_num(extra.get("cost", cost)),
                            meta=extra.get("meta") or None)
            return "✅ " + json.dumps(res, ensure_ascii=False)
        if o in ("get", "lookup", "ask"):
            if not str(prompt or "").strip():
                return "❌ gptcache get needs a prompt"
            if float(threshold) >= 0:
                kw["threshold"] = float(threshold)
            res = cache.lookup(prompt, **kw)
            return "✅ " + json.dumps(res, ensure_ascii=False)[:12000]
        if o == "search":
            rows = cache.search(prompt, ns=ns, k=int(limit or 5),
                                model=model, system=system,
                                params=kw.get("params"))
            return "✅ " + json.dumps(rows, ensure_ascii=False)
        if o == "list":
            rows = cache.list_entries(ns=ns if str(ns or "") not in ("", "default")
                                      else "", limit=limit)
            return "✅ " + json.dumps(rows, ensure_ascii=False)[:12000]
        if o == "ns":
            view = cache.stats_view()["namespaces"]
            return "✅ " + json.dumps(view, indent=2, ensure_ascii=False)[:8000]
        if o == "delete":
            return ("✅ deleted " + str(key)) if cache.delete(key) else \
                "❌ unknown key"
        if o == "evict":
            res = cache.evict(ns if str(ns or "") not in ("", "default") else "",
                              force=True)
            return "✅ " + json.dumps(res, ensure_ascii=False)
        if o == "flush":
            res = cache.clear(ns, confirm=bool(confirm))
            if not res.get("ok"):
                return "❌ flush needs confirm=true (data deletion)"
            return "✅ " + json.dumps(res, ensure_ascii=False)
        if o == "warm":
            out = cache.warm(payload or "[]", model=model, ns=ns)
            return "✅ " + json.dumps(out, ensure_ascii=False)
        if o == "export":
            data = cache.export_ns(ns if str(ns or "") not in ("", "default") else "")
            return "✅ " + json.dumps(data, ensure_ascii=False)[:12000]
        if o == "import":
            res = cache.import_entries(payload or "{}", ns=ns)
            return "✅ " + json.dumps(res, ensure_ascii=False)
        if o == "demo":
            return "✅ " + json.dumps(demo(), ensure_ascii=False)
        if o == "bench":
            size = int(entries) if int(entries or 0) > 0 else (
                int(ttl) if float(ttl) > 0 else 2000)
            return "✅ " + json.dumps(bench(entries=size,
                                          probes=int(limit or 200)),
                                    ensure_ascii=False)
        if o == "audit":
            rows = audit_tail(int(limit or 20))
            return "\n".join(rows) if rows else "🧠 gptcache audit: khaali"
        if o == "verify":
            return "✅ " + json.dumps(verify_audit(), ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:                       # noqa: BLE001
        return "❌ gptcache %s: %s: %s" % (o, type(exc).__name__, str(exc)[:160])


def handle_gptcache_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() not in ("gptcache", "semcache",
                                               "gpt_cache"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    a = parts[2].strip() if len(parts) > 2 else ""
    rest = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status", "help"):
        return check_view()
    if sub in ("stats", "ns"):
        return tool_gptcache("stats" if sub == "stats" else "ns")
    if sub == "list":
        return tool_gptcache("list", ns=a or "default", limit=50)
    if sub == "get":
        return tool_gptcache("get", ns=a or "default", prompt=rest)
    if sub in ("ask", "lookup"):
        return tool_gptcache("lookup", ns=a or "default", prompt=rest)
    if sub == "search":
        return tool_gptcache("search", ns=a or "default", prompt=rest,
                             limit=5)
    if sub == "put":
        return tool_gptcache("put", ns=a or "default", payload=rest)
    if sub == "delete":
        return tool_gptcache("delete", key=a)
    if sub == "evict":
        return tool_gptcache("evict", ns=a or "default")
    if sub == "flush":
        words = rest.split()
        confirm = bool(words) and words[0].casefold() in ("yes", "confirm",
                                                          "true", "y")
        return tool_gptcache("flush", ns=a or "default", confirm=confirm)
    if sub == "config":
        return tool_gptcache("config", ns=a or "default", options=rest)
    if sub == "warm":
        return tool_gptcache("warm", ns=a or "default", payload=rest)
    if sub == "export":
        return tool_gptcache("export", ns=a or "default")
    if sub == "demo":
        return tool_gptcache("demo")
    if sub == "bench":
        n = int(a) if str(a).isdigit() else 2000
        return tool_gptcache("bench", entries=n, limit=200)
    if sub == "audit":
        return tool_gptcache("audit", limit=int(a) if str(a).isdigit() else 20)
    if sub == "verify":
        return tool_gptcache("verify")
    return "❌ " + _USAGE


def gptcache_get_info() -> Dict[str, Any]:
    """Discovery/registry info (stable shape used by integration audit)."""
    view = stats()
    return {
        "name": "gptcache_layer",
        "version": VERSION,
        "license": LICENSE,
        "source": SOURCE,
        "available": True,
        "backend": view["backend"]["kind"],
        "entries": view["entries"],
        "hit_rate": view["hit_rate"],
        "capabilities": [
            "put", "lookup", "search", "cached_call", "configure",
            "evict", "export", "import_entries", "stats", "demo", "bench",
        ],
    }
