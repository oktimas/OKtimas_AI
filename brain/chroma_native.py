"""Chroma — native stdlib port (repo #27, Apache-2.0).

Feature source: ``chroma-core/chroma`` (Apache-2.0, verbatim license in
``external/chroma/LICENSE``). House implementation, no ``chromadb`` package,
no server, no network, no API key, no model download.

What is ported (the surface that makes Chroma *Chroma*):

* ``Client`` — collections lifecycle, persistence, heartbeat, reset.
* ``Collection`` — ``add`` / ``upsert`` / ``update`` / ``get`` / ``query`` /
  ``delete`` / ``count`` / ``peek`` / ``modify`` with Chroma's nested
  result shape (``{"ids": [[...]], "documents": [[...]], ...}``).
* Embedding functions — injectable callable ``Sequence[str] -> Sequence[vec]``
  (``ef=my_model`` or ``collection.embedding_function = fn``); the offline
  default is a deterministic signed-hash embedder so behaviour is testable
  without weights.
* ``where`` metadata filter grammar — implicit equality, ``$eq``/``$ne``/
  ``$gt``/``$gte``/``$lt``/``$lte``/``$in``/``$nin`` plus ``$and``/``$or``
  (nested, Chroma 0.4+ style).
* ``where_document`` grammar — ``$contains``/``$not_contains``/``$regex``
  with ``$and``/``$or``.
* Distance spaces ``l2`` (squared), ``cosine`` (1 - cos), ``ip``
  (1 - dot) from ``metadata={"hnsw:space": ...}``, always reported
  sorted ascending like Chroma.
* ``include`` handling: ``documents``, ``metadatas``, ``distances``,
  ``embeddings``; default ``["metadatas", "documents", "distances"]`` on
  query, ``["metadatas", "documents"]`` on get.
* Chroma's validation errors (``DuplicateIDError``, missing collection,
  wrong vector dimension, metadata value types) as ``ChromaError``.

Honest limits (stated once, not hidden): no HNSW graph (exact scan, like
Chroma with ``hnsw:search_ef`` large enough to cover the collection), no
server/HTTP API, no multi-node replication, embeddings are hashes rather
than a trained model unless you inject one, single-writer JSON store.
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
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

VERSION = "1.0.0-oktimas-port"
LICENSE = "Apache-2.0"
SOURCE = "https://github.com/chroma-core/chroma"

_DIM = 256

# --------------------------------------------------------------------------
# errors
# --------------------------------------------------------------------------


class ChromaError(Exception):
    """Any user-facing Chroma error (validation, missing collection, ...)."""


class DuplicateIDError(ChromaError):
    pass


class NotFoundError(ChromaError):
    pass


# --------------------------------------------------------------------------
# deterministic offline embedding function
# --------------------------------------------------------------------------

_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> List[str]:
    return _WORD_RE.findall(str(text or "").casefold())


def _bucket(feature: str, dim: int) -> tuple:
    """Signed hash bucket for a feature — stable across processes."""
    digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
    value = int.from_bytes(digest, "big")
    return value % dim, 1.0 if (value >> 63) & 1 else -1.0


def _normalise(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(v * v for v in vec))
    if not norm:
        return vec
    return [v / norm for v in vec]


class HashingEmbedder:
    """Offline embedding function (word + bigram + char trigram signed hash).

    Behaves like a Chroma ``EmbeddingFunction``: callable with a list of
    strings, returns a list of equal-length float vectors. Deterministic for
    a given ``dim`` and ``seed`` — nothing is downloaded and nothing is
    random per process.
    """

    def __init__(self, dim: int = _DIM, seed: str = "oktimas") -> None:
        if int(dim) < 8:
            raise ChromaError("embedding dim must be >= 8")
        self.dim = int(dim)
        self.seed = str(seed)

    def name(self) -> str:
        return "oktimas-hashing-%d" % self.dim

    def _feature(self, feat: str) -> tuple:
        return _bucket(self.seed + "|" + feat, self.dim)

    def embed(self, text: str) -> List[float]:
        vec = [0.0] * self.dim
        toks = _tokens(text)
        for tok in toks:
            idx, sign = self._feature("w:" + tok)
            vec[idx] += 1.0 * sign
        for a, b in zip(toks, toks[1:]):
            idx, sign = self._feature("b:%s_%s" % (a, b))
            vec[idx] += 0.5 * sign
        compact = re.sub(r"[^a-z0-9]+", " ", str(text or "").casefold())
        for word in compact.split():
            padded = "#%s#" % word
            for i in range(len(padded) - 2):
                idx, sign = self._feature("c:" + padded[i:i + 3])
                vec[idx] += 0.25 * sign
        return [round(v, 6) for v in _normalise(vec)]

    def __call__(self, input: Sequence[str]) -> List[List[float]]:  # noqa: A002
        return [self.embed(text) for text in input]

    embed_documents = __call__

    def embed_query(self, input: Sequence[str]) -> List[List[float]]:  # noqa: A002
        return self.__call__(input)


_DEFAULT_EF = HashingEmbedder()


def _as_embedder(fn: Any) -> Callable[[Sequence[str]], List[List[float]]]:
    if fn is None:
        return _DEFAULT_EF
    if callable(fn):
        return fn
    raise ChromaError("embedding_function must be callable")


def _embed(ef: Callable[[Sequence[str]], List[List[float]]],
           texts: Sequence[str]) -> List[List[float]]:
    """Call an embedding function defensively and coerce the result."""
    raw = ef(list(texts))
    if hasattr(raw, "tolist"):  # numpy/pandas interop without importing them
        raw = raw.tolist()
    out: List[List[float]] = []
    for vec in raw:
        if hasattr(vec, "tolist"):
            vec = vec.tolist()
        try:
            out.append([float(x) for x in vec])
        except Exception as exc:  # pragma: no cover - defensive
            raise ChromaError("embedding function returned a non-numeric "
                              "vector: %s" % exc)
    if len(out) != len(texts):
        raise ChromaError("embedding function returned %d vectors for %d texts"
                          % (len(out), len(texts)))
    return out


# --------------------------------------------------------------------------
# distances (Chroma semantics)
# --------------------------------------------------------------------------


def _dot(a: Sequence[float], b: Sequence[float]) -> float:
    return float(sum(x * y for x, y in zip(a, b)))


def distance(a: Sequence[float], b: Sequence[float], space: str = "l2") -> float:
    """Chroma distance: lower is closer for all three spaces."""
    space = (space or "l2").lower()
    if space == "cosine":
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        if not na or not nb:
            return 1.0
        return 1.0 - (_dot(a, b) / (na * nb))
    if space == "ip":
        return 1.0 - _dot(a, b)
    return float(sum((x - y) ** 2 for x, y in zip(a, b)))


def similarity(a: Sequence[float], b: Sequence[float], space: str = "cosine") -> float:
    """Convenience inverse of :func:`distance` clamped to [0, 1]."""
    if space == "l2":
        d = distance(a, b, "l2")
        return 1.0 / (1.0 + d)
    return max(0.0, 1.0 - distance(a, b, space))


_SPACES = {"l2", "cosine", "ip"}


def _space_of(metadata: Optional[Dict[str, Any]]) -> str:
    if not metadata:
        return "l2"
    raw = metadata.get("hnsw:space", "l2")
    space = str(raw).lower()
    if space not in _SPACES:
        raise ChromaError("unknown hnsw:space %r (use l2, cosine or ip)" % raw)
    return space


# --------------------------------------------------------------------------
# where / where_document filter engine
# --------------------------------------------------------------------------


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _comparable(left: Any, right: Any) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return isinstance(left, bool) and isinstance(right, bool)
    if _is_number(left) and _is_number(right):
        return True
    return isinstance(left, str) and isinstance(right, str)


def _same(left: Any, right: Any) -> bool:
    """Equality that keeps Python's bool/int overlap out of filters."""
    if isinstance(left, bool) != isinstance(right, bool):
        return False
    return left == right


def _cmp(left: Any, right: Any, op: str) -> bool:
    if op == "$eq":
        return _same(left, right)
    if op == "$ne":
        return not _same(left, right)
    if not _comparable(left, right):
        return False
    if op == "$gt":
        return left > right
    if op == "$gte":
        return left >= right
    if op == "$lt":
        return left < right
    if op == "$lte":
        return left <= right
    raise ChromaError("unknown metadata operator %r" % op)


_META_OPS = {"$eq", "$ne", "$gt", "$gte", "$lt", "$lte", "$in", "$nin"}


def _match_field(meta: Dict[str, Any], key: str, condition: Any) -> bool:
    present = key in meta
    if isinstance(condition, dict):
        if not condition:
            raise ChromaError("empty condition for metadata key %r" % key)
        for op, operand in condition.items():
            if op not in _META_OPS:
                raise ChromaError("unsupported metadata operator %r" % op)
            if op in ("$in", "$nin"):
                if not isinstance(operand, (list, tuple, set)):
                    raise ChromaError("%s needs a list operand" % op)
                hit = present and any(_same(value, meta.get(key)) for value in operand)
                if op == "$nin" and hit:
                    return False
                if op == "$in" and not hit:
                    return False
                continue
            if not present:
                return False
            if not _cmp(meta.get(key), operand, op):
                return False
        return True
    return present and _same(meta.get(key), condition)


def match_where(meta: Dict[str, Any], where: Optional[Dict[str, Any]]) -> bool:
    """Evaluate a Chroma ``where`` clause against one metadata dict."""
    if not where:
        return True
    if not isinstance(where, dict):
        raise ChromaError("where must be a dict")
    for key, condition in where.items():
        if key in ("$and", "$or"):
            if not isinstance(condition, (list, tuple)) or not condition:
                raise ChromaError("%s needs a non-empty list" % key)
            results = [match_where(meta, sub) for sub in condition]
            if key == "$and" and not all(results):
                return False
            if key == "$or" and not any(results):
                return False
            continue
        if key.startswith("$"):
            raise ChromaError("unsupported logical operator %r" % key)
        if not _match_field(meta, key, condition):
            return False
    return True


_DOC_OPS = {"$contains", "$not_contains", "$regex"}


def match_where_document(document: Optional[str],
                         where_document: Optional[Dict[str, Any]]) -> bool:
    """Evaluate a Chroma ``where_document`` clause against one document."""
    if not where_document:
        return True
    if not isinstance(where_document, dict):
        raise ChromaError("where_document must be a dict")
    text = document or ""
    for key, condition in where_document.items():
        if key in ("$and", "$or"):
            if not isinstance(condition, (list, tuple)) or not condition:
                raise ChromaError("%s needs a non-empty list" % key)
            results = [match_where_document(text, sub) for sub in condition]
            if key == "$and" and not all(results):
                return False
            if key == "$or" and not any(results):
                return False
            continue
        if key not in _DOC_OPS:
            raise ChromaError("unsupported where_document operator %r" % key)
        needle = str(condition)
        if key == "$contains":
            if needle not in text:
                return False
        elif key == "$not_contains":
            if needle in text:
                return False
        else:  # $regex
            try:
                if re.search(needle, text) is None:
                    return False
            except re.error as exc:
                raise ChromaError("bad regex %r: %s" % (needle, exc))
    return True


# --------------------------------------------------------------------------
# metadata validation (Chroma accepts str/int/float/bool values only)
# --------------------------------------------------------------------------


def _check_metadata(meta: Any, label: str = "metadata") -> Optional[Dict[str, Any]]:
    if meta is None:
        return None
    if not isinstance(meta, dict):
        raise ChromaError("%s must be a dict" % label)
    clean: Dict[str, Any] = {}
    for key, value in meta.items():
        if not isinstance(key, str) or not key:
            raise ChromaError("%s keys must be non-empty strings" % label)
        if isinstance(value, (str, bool)):
            clean[key] = value
        elif isinstance(value, (int, float)):
            clean[key] = value
        elif value is None:
            continue
        else:
            raise ChromaError("%s[%r] must be str/int/float/bool" % (label, key))
    return clean


def _check_ids(ids: Any) -> List[str]:
    if isinstance(ids, str):
        raise ChromaError("Expected IDs to be a list, got str")
    if not isinstance(ids, (list, tuple)):
        raise ChromaError("Expected IDs to be a list")
    if not ids:
        raise ChromaError("Expected IDs to be a non-empty list")
    out: List[str] = []
    for value in ids:
        if not isinstance(value, str) or not value:
            raise ChromaError("Expected each ID to be a non-empty string")
        out.append(value)
    if len(set(out)) != len(out):
        raise DuplicateIDError("Expected IDs to be unique, got duplicates")
    return out
# --------------------------------------------------------------------------
# audit (hash-chained, redacted)
# --------------------------------------------------------------------------

_AUDIT_LOCK = threading.RLock()
_AUDIT_HASH: Dict[str, str] = {}


def _data_dir() -> Path:
    return Path(__file__).resolve().parent / "data"


def _state_path() -> Path:
    env = os.environ.get("OKTIMAS_CHROMA_NATIVE_STATE")
    return Path(env) if env else _data_dir() / "chroma_native_state.json"


def _audit_path() -> Path:
    env = os.environ.get("OKTIMAS_CHROMA_AUDIT")
    return Path(env) if env else _data_dir() / "chroma_native_audit.jsonl"


def _audit(op: str, **fields: Any) -> None:
    """Append one redacted, hash-chained audit record (never raises)."""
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
            record = {
                "ts": round(time.time(), 3),
                "tool": "chroma_native",
                "op": op,
                "prev": prev,
                "detail": {k: _redact(v) for k, v in fields.items()},
            }
            payload = json.dumps(record, sort_keys=True, ensure_ascii=False)
            record["hash"] = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
            with path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            _AUDIT_HASH[str(path)] = record["hash"]
    except Exception:
        return


def _redact(value: Any) -> Any:
    if isinstance(value, str):
        return value if len(value) <= 60 else value[:57] + "..."
    if isinstance(value, (list, tuple)):
        return "[%d items]" % len(value)
    if isinstance(value, dict):
        return "{%d keys}" % len(value)
    return value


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
# persistence helpers
# --------------------------------------------------------------------------


def _atomic_write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, path)


def _blank_state() -> Dict[str, Any]:
    return {"version": VERSION, "created": round(time.time(), 3),
            "collections": {}}


# --------------------------------------------------------------------------
# Collection
# --------------------------------------------------------------------------


class Collection:
    """A Chroma collection handle (all state lives in the owning client)."""

    def __init__(self, client: "Client", name: str,
                 embedding_function: Any = None) -> None:
        self._client = client
        self._name = name
        self._ef = _as_embedder(embedding_function) if embedding_function else None

    # ---- identity -------------------------------------------------------
    @property
    def name(self) -> str:
        return self._name

    @property
    def id(self) -> str:
        return self._raw()["id"]

    @property
    def metadata(self) -> Dict[str, Any]:
        return dict(self._raw().get("metadata") or {})

    @property
    def embedding_function(self) -> Any:
        return self._ef or self._client.embedding_function

    @embedding_function.setter
    def embedding_function(self, fn: Any) -> None:
        self._ef = _as_embedder(fn)

    def __len__(self) -> int:
        return self.count()

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return "Collection(%r, docs=%d)" % (self._name, self.count())

    # ---- internals ------------------------------------------------------
    def _raw(self) -> Dict[str, Any]:
        state = self._client._load()
        data = state["collections"].get(self._name)
        if data is None:
            raise NotFoundError("Collection %s does not exist." % self._name)
        return data

    def _mutate(self, fn: Callable[[Dict[str, Any]], Any]) -> Any:
        with self._client._lock:
            state = self._client._load()
            data = state["collections"].get(self._name)
            if data is None:
                raise NotFoundError("Collection %s does not exist." % self._name)
            try:
                result = fn(data)
            except Exception:
                # never leave the in-memory cache ahead of the file on error
                self._client._drop_cache()
                raise
            state["version"] = VERSION
            self._client._save(state)
            return result

    def _dim(self) -> int:
        data = self._raw()
        for doc in data["docs"].values():
            emb = doc.get("embedding")
            if emb:
                return len(emb)
        return 0

    def _check_dim(self, vectors: List[List[float]]) -> None:
        dim = self._dim()
        if not dim:
            return
        for vec in vectors:
            if len(vec) != dim:
                raise ChromaError(
                    "Dimensionality of %d does not match collection "
                    "dimensionality %d" % (len(vec), dim))

    # ---- writes ---------------------------------------------------------
    def add(self, ids: Any = None, embeddings: Any = None,
            metadatas: Any = None, documents: Any = None) -> None:
        self._write(ids, embeddings, metadatas, documents, mode="add")

    def upsert(self, ids: Any = None, embeddings: Any = None,
               metadatas: Any = None, documents: Any = None) -> None:
        self._write(ids, embeddings, metadatas, documents, mode="upsert")

    def _write(self, ids: Any, embeddings: Any, metadatas: Any,
               documents: Any, mode: str) -> None:
        id_list = _check_ids(ids)
        n = len(id_list)
        doc_list = _as_list(documents, n, "documents")
        meta_list = _as_list(metadatas, n, "metadatas")
        emb_list = _as_list(embeddings, n, "embeddings")

        vectors: List[List[float]] = []
        if emb_list is not None:
            vectors = [[float(x) for x in vec] for vec in emb_list]
            self._check_dim(vectors)
        else:
            if doc_list is None:
                raise ChromaError(
                    "You must provide embeddings or documents to %s" % mode)
            if any(doc is None for doc in doc_list):
                raise ChromaError("documents must not contain null entries")
            vectors = _embed(self.embedding_function, doc_list)

        for vec in vectors:
            if not vec:
                raise ChromaError("empty embedding")
        if vectors:
            self._check_dim(vectors)
        clean_metas = ([_check_metadata(m) for m in meta_list]
                       if meta_list is not None else None)

        def _apply(data: Dict[str, Any]) -> None:
            dim = 0
            for doc in data["docs"].values():
                if doc.get("embedding"):
                    dim = len(doc["embedding"])
                    break
            if dim and vectors and len(vectors[0]) != dim:
                raise ChromaError(
                    "Dimensionality of %d does not match collection "
                    "dimensionality %d" % (len(vectors[0]), dim))
            if mode == "add":
                clash = [i for i in id_list if i in data["docs"]]
                if clash:
                    raise DuplicateIDError(
                        "Expected IDs to be unique, got duplicates: %s"
                        % ", ".join(clash[:5]))
            for pos, doc_id in enumerate(id_list):
                data["seq"] = int(data.get("seq", 0)) + 1
                entry = data["docs"].get(doc_id) or {}
                document = doc_list[pos] if doc_list is not None else entry.get("document")
                metadata = (clean_metas[pos] if clean_metas is not None
                            else entry.get("metadata"))
                data["docs"][doc_id] = {
                    "document": document,
                    "metadata": metadata,
                    "embedding": [round(v, 6) for v in vectors[pos]],
                    "seq": data["seq"],
                }

        self._mutate(_apply)
        _audit(mode, collection=self._name, ids=n,
               with_documents=doc_list is not None,
               with_embeddings=emb_list is not None)

    def update(self, ids: Any = None, embeddings: Any = None,
               metadatas: Any = None, documents: Any = None) -> None:
        id_list = _check_ids(ids)
        n = len(id_list)
        doc_list = _as_list(documents, n, "documents")
        meta_list = _as_list(metadatas, n, "metadatas")
        emb_list = _as_list(embeddings, n, "embeddings")
        if doc_list is None and meta_list is None and emb_list is None:
            raise ChromaError("update needs documents, metadatas or embeddings")
        vectors = [[float(x) for x in vec] for vec in emb_list] if emb_list else None
        if vectors:
            self._check_dim(vectors)
        clean_metas = ([_check_metadata(m) for m in meta_list]
                       if meta_list is not None else None)

        def _apply(data: Dict[str, Any]) -> None:
            missing = [i for i in id_list if i not in data["docs"]]
            if missing:
                raise NotFoundError("IDs not found in collection: %s"
                                    % ", ".join(missing[:5]))
            for pos, doc_id in enumerate(id_list):
                entry = data["docs"][doc_id]
                if doc_list is not None and doc_list[pos] is not None:
                    entry["document"] = doc_list[pos]
                if meta_list is not None:
                    entry["metadata"] = clean_metas[pos]
                if vectors is not None:
                    entry["embedding"] = [round(v, 6) for v in vectors[pos]]
                data["seq"] = int(data.get("seq", 0)) + 1
                entry["seq"] = data["seq"]

        self._mutate(_apply)
        _audit("update", collection=self._name, ids=n)

    def delete(self, ids: Any = None, where: Any = None,
               where_document: Any = None) -> List[str]:
        if ids is None and where is None and where_document is None:
            raise ChromaError("delete needs ids, where or where_document")
        id_list = _check_ids(ids) if ids is not None else None

        def _apply(data: Dict[str, Any]) -> List[str]:
            removed: List[str] = []
            if id_list is not None:
                for doc_id in id_list:
                    if data["docs"].pop(doc_id, None) is not None:
                        removed.append(doc_id)
            else:
                for doc_id, entry in list(data["docs"].items()):
                    if match_where(entry.get("metadata") or {}, where) and \
                            match_where_document(entry.get("document"), where_document):
                        del data["docs"][doc_id]
                        removed.append(doc_id)
            return removed

        removed = self._mutate(_apply)
        _audit("delete", collection=self._name, ids=len(removed))
        return removed

    def modify(self, name: Optional[str] = None,
               metadata: Optional[Dict[str, Any]] = None) -> None:
        clean = _check_metadata(metadata) if metadata is not None else None
        new_name = str(name) if name else self._name
        with self._client._lock:
            state = self._client._load()
            data = state["collections"].get(self._name)
            if data is None:
                raise NotFoundError("Collection %s does not exist." % self._name)
            if new_name != self._name:
                if new_name in state["collections"]:
                    raise ChromaError("Collection %s already exists." % new_name)
                state["collections"][new_name] = data
                del state["collections"][self._name]
                data["name"] = new_name
                self._name = new_name
            if clean is not None:
                merged = dict(data.get("metadata") or {})
                merged.update(clean)
                data["metadata"] = merged
                data["space"] = _space_of(merged)
            self._client._save(state)
        _audit("modify", collection=self._name)

    # ---- reads ----------------------------------------------------------
    def count(self) -> int:
        return len(self._raw()["docs"])

    def _rows(self) -> List[tuple]:
        data = self._raw()
        rows = [(doc_id, entry) for doc_id, entry in data["docs"].items()]
        rows.sort(key=lambda kv: kv[1].get("seq", 0))
        return rows

    def _selected(self, ids: Any, where: Any, where_document: Any) -> List[tuple]:
        rows = self._rows()
        if ids is not None:
            wanted = set(_check_ids(ids))
            rows = [kv for kv in rows if kv[0] in wanted]
        if where or where_document:
            rows = [kv for kv in rows
                    if match_where(kv[1].get("metadata") or {}, where)
                    and match_where_document(kv[1].get("document"), where_document)]
        return rows

    def get(self, ids: Any = None, where: Any = None,
            where_document: Any = None, limit: Optional[int] = None,
            offset: int = 0, include: Any = None) -> Dict[str, Any]:
        rows = self._selected(ids, where, where_document)
        offset = max(0, int(offset or 0))
        if limit is not None:
            rows = rows[offset:offset + max(0, int(limit))]
        elif offset:
            rows = rows[offset:]
        return _pack(rows, include, ("metadatas", "documents"), nested=False,
                     space=_space_of(self._raw().get("metadata")))

    def peek(self, limit: int = 10) -> Dict[str, Any]:
        return self.get(limit=max(1, int(limit)))

    def query(self, query_texts: Any = None, query_embeddings: Any = None,
              n_results: int = 10, where: Any = None,
              where_document: Any = None, include: Any = None) -> Dict[str, Any]:
        if query_texts is None and query_embeddings is None:
            raise ChromaError("query needs query_texts or query_embeddings")
        if query_texts is not None:
            texts = [query_texts] if isinstance(query_texts, str) else list(query_texts)
            if not texts:
                raise ChromaError("query_texts must be non-empty")
            queries = _embed(self.embedding_function, texts)
        else:
            rows = query_embeddings
            if isinstance(rows, (list, tuple)) and rows and isinstance(rows[0], (int, float)):
                rows = [rows]
            queries = [[float(x) for x in vec] for vec in (rows or [])]
            if not queries:
                raise ChromaError("query_embeddings must be non-empty")
        data = self._raw()
        space = _space_of(data.get("metadata"))
        dim = self._dim()
        for vec in queries:
            if dim and len(vec) != dim:
                raise ChromaError(
                    "Dimensionality of %d does not match collection "
                    "dimensionality %d" % (len(vec), dim))
        rows = self._selected(None, where, where_document)
        if not rows:
            n = len(queries)
            return {"ids": [[] for _ in range(n)],
                    "documents": [[] for _ in range(n)],
                    "metadatas": [[] for _ in range(n)],
                    "distances": [[] for _ in range(n)],
                    "embeddings": [[] for _ in range(n)],
                    "data": [[] for _ in range(n)],
                    "include": _include_of(include,
                                           ("metadatas", "documents", "distances"))}
        results: List[tuple] = []
        prepared = []
        for doc_id, entry in rows:
            emb = entry.get("embedding") or []
            prepared.append((doc_id, entry, emb,
                             math.sqrt(sum(v * v for v in emb))))
        for vec in queries:
            qnorm = math.sqrt(sum(v * v for v in vec))
            scored = []
            for doc_id, entry, emb, dnorm in prepared:
                if space == "cosine":
                    dist = 1.0 - ((_dot(vec, emb) / (qnorm * dnorm))
                                  if qnorm and dnorm else 0.0)
                elif space == "ip":
                    dist = 1.0 - _dot(vec, emb)
                else:
                    dist = float(sum((a - b) ** 2 for a, b in zip(vec, emb)))
                scored.append((dist, doc_id, entry))
            scored.sort(key=lambda item: (item[0], item[2].get("seq", 0)))
            results.append(scored[:max(1, int(n_results))])
        packed: Dict[str, Any] = {"ids": [], "documents": [], "metadatas": [],
                                  "distances": [], "embeddings": [], "data": [],
                                  "include": _include_of(
                                      include,
                                      ("metadatas", "documents", "distances"))}
        for scored in results:
            packed["ids"].append([doc_id for _, doc_id, _ in scored])
            packed["documents"].append([entry.get("document") for _, _, entry in scored])
            packed["metadatas"].append([entry.get("metadata") for _, _, entry in scored])
            packed["distances"].append([round(dist, 6) for dist, _, _ in scored])
            packed["embeddings"].append([entry.get("embedding") for _, _, entry in scored])
            packed["data"].append(None)
        _audit("query", collection=self._name, queries=len(queries),
               n_results=int(n_results), filtered=bool(where or where_document))
        return packed


def _as_list(value: Any, expected: int, label: str) -> Optional[List[Any]]:
    if value is None:
        return None
    if not isinstance(value, (list, tuple)):
        raise ChromaError("%s must be a list" % label)
    if len(value) != expected:
        raise ChromaError("Expected %s to have length %d, got %d"
                          % (label, expected, len(value)))
    return list(value)


def _include_of(include: Any, default: Sequence[str]) -> List[str]:
    if include is None:
        return list(default)
    if isinstance(include, str):
        include = [include]
    out: List[str] = []
    for name in include:
        name = str(name)
        if name == "data":
            continue
        if name not in ("documents", "metadatas", "distances", "embeddings", "ids"):
            raise ChromaError("unknown include field %r" % name)
        if name not in out:
            out.append(name)
    return out


def _pack(rows: List[tuple], include: Any, default: Sequence[str],
          nested: bool, space: str) -> Dict[str, Any]:
    fields = _include_of(include, default)
    ids = [doc_id for doc_id, _ in rows]
    docs = [entry.get("document") for _, entry in rows]
    metas = [entry.get("metadata") for _, entry in rows]
    embs = [entry.get("embedding") for _, entry in rows]
    out: Dict[str, Any] = {"ids": ids, "documents": docs, "metadatas": metas,
                           "embeddings": embs, "data": None,
                           "include": fields}
    if nested:
        out = {k: ([v] if isinstance(v, list) else v) for k, v in out.items()}
    return out


# --------------------------------------------------------------------------
# Client
# --------------------------------------------------------------------------


class Client:
    """Local Chroma client — collections, persistence, heartbeat."""

    def __init__(self, path: Any = None, settings: Any = None,
                 embedding_function: Any = None) -> None:
        self.path = Path(path) if path else _state_path()
        self.settings = settings or {}
        self._lock = threading.RLock()
        self._ef = _as_embedder(embedding_function) if embedding_function else _DEFAULT_EF
        self._cache: Optional[Dict[str, Any]] = None
        self._stamp: Any = None

    # ---- config ---------------------------------------------------------
    @property
    def embedding_function(self) -> Any:
        return self._ef

    @embedding_function.setter
    def embedding_function(self, fn: Any) -> None:
        self._ef = _as_embedder(fn)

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

    # ---- lifecycle ------------------------------------------------------
    def heartbeat(self) -> int:
        return int(time.time() * 1000)

    def reset(self) -> bool:
        with self._lock:
            self._save(_blank_state())
        _audit("reset")
        return True

    def list_collections(self) -> List[Collection]:
        state = self._load()
        return [Collection(self, name) for name in state["collections"]]

    def count_collections(self) -> int:
        return len(self._load()["collections"])

    def create_collection(self, name: str, metadata: Any = None,
                          embedding_function: Any = None,
                          get_or_create: bool = False,
                          configuration: Any = None) -> Collection:
        if not isinstance(name, str) or not name:
            raise ChromaError("collection name must be a non-empty string")
        clean = _check_metadata(metadata, "collection metadata") or {}
        space = _space_of(clean)
        with self._lock:
            state = self._load()
            if name in state["collections"]:
                if get_or_create:
                    return Collection(self, name, embedding_function)
                raise ChromaError("Collection %s already exists." % name)
            state["collections"][name] = {
                "id": str(hashlib.sha1(name.encode("utf-8")).hexdigest()[:32]),
                "name": name,
                "metadata": clean,
                "space": space,
                "seq": 0,
                "docs": {},
                "created": round(time.time(), 3),
            }
            self._save(state)
        _audit("create_collection", collection=name, space=space)
        return Collection(self, name, embedding_function)

    def get_or_create_collection(self, name: str, metadata: Any = None,
                                 embedding_function: Any = None,
                                 configuration: Any = None) -> Collection:
        return self.create_collection(name, metadata=metadata,
                                      embedding_function=embedding_function,
                                      get_or_create=True)

    def get_collection(self, name: str, embedding_function: Any = None,
                       id: Any = None) -> Collection:
        state = self._load()
        if name not in state["collections"]:
            raise NotFoundError("Collection %s does not exist." % name)
        return Collection(self, name, embedding_function)

    def delete_collection(self, name: str) -> None:
        with self._lock:
            state = self._load()
            if name not in state["collections"]:
                raise NotFoundError("Collection %s does not exist." % name)
            del state["collections"][name]
            self._save(state)
        _audit("delete_collection", collection=name)

    # ---- observability --------------------------------------------------
    def stats(self) -> Dict[str, Any]:
        state = self._load()
        docs = sum(len(c.get("docs") or {}) for c in state["collections"].values())
        size = self.path.stat().st_size if self.path.exists() else 0
        return {
            "version": VERSION,
            "license": LICENSE,
            "client": str(self.path),
            "collections": len(state["collections"]),
            "documents": docs,
            "state_bytes": size,
            "embedder": getattr(self._ef, "name", lambda: "custom")(),
            "audit": verify_audit(),
        }


_DEFAULT_CLIENT: Optional[Client] = None


def get_client(path: Any = None) -> Client:
    """Process-wide default client (keeps CLI state between tool calls)."""
    global _DEFAULT_CLIENT
    if path is not None:
        return Client(path)
    if _DEFAULT_CLIENT is None:
        _DEFAULT_CLIENT = Client()
    return _DEFAULT_CLIENT


def reset_client() -> None:
    global _DEFAULT_CLIENT
    _DEFAULT_CLIENT = None


# --------------------------------------------------------------------------
# human-facing views
# --------------------------------------------------------------------------


def check_view() -> str:
    client = get_client()
    st = client.stats()
    lines = [
        "🧠 CHROMA NATIVE %s [%s]" % (st["version"], LICENSE),
        "   collections=%d documents=%d state=%.1f KB"
        % (st["collections"], st["documents"], st["state_bytes"] / 1024.0),
        "   embedder=%s  audit=%s"
        % (st["embedder"], "ok" if st["audit"]["ok"] else "BROKEN"),
        "   commands: chroma_native check | collections | create <name> [space] |"
        " drop <name> | addtext <col> <id> <text> | query <col> <text> [k] |"
        " get <col> [limit] | delete <col> <id> | count <col> | peek <col> |"
        " demo | bench [n] | audit | verify | reset",
    ]
    return "\n".join(lines)


def stats_text() -> str:
    return json.dumps(get_client().stats(), indent=2, ensure_ascii=False)


def tool_chroma_vec(op: str = "check", collection: str = "", ids: Any = None,
                    documents: Any = None, metadatas: Any = None,
                    embeddings: Any = None, query: str = "", k: int = 5,
                    where: Any = None, where_document: Any = None,
                    include: Any = None, limit: int = 10, offset: int = 0,
                    name: str = "", metadata: Any = None, n: int = 400,
                    **kw: Any) -> str:
    """Registry tool ``chroma_native`` — returns text, never raises."""
    action = str(op or "check").strip().casefold()
    try:
        client = get_client()
        if action in ("check", "status", "help"):
            return check_view()
        if action == "stats":
            return stats_text()
        if action in ("collections", "list"):
            rows = []
            for coll in client.list_collections():
                rows.append({"name": coll.name, "count": coll.count(),
                             "metadata": coll.metadata})
            return json.dumps({"collections": rows}, indent=2, ensure_ascii=False)
        if action in ("create", "get_or_create"):
            coll = client.create_collection(
                str(collection or name), metadata=_json_or(metadata, None),
                get_or_create=(action == "get_or_create"))
            return "✅ collection %s (%s)" % (coll.name, coll.metadata)
        if action in ("drop", "delete_collection"):
            client.delete_collection(str(collection or name))
            return "✅ dropped %s" % (collection or name)
        if action in ("add", "upsert", "update"):
            coll = client.get_collection(str(collection))
            payload = dict(ids=ids, documents=_json_or(documents, None),
                           metadatas=_json_or(metadatas, None),
                           embeddings=_json_or(embeddings, None))
            getattr(coll, action)(**payload)
            return "✅ %s %d id(s) → %s (count=%d)" % (
                action, len(list(ids or [])), coll.name, coll.count())
        if action == "query":
            coll = client.get_collection(str(collection))
            res = coll.query(query_texts=[query] if query else None,
                             query_embeddings=_json_or(embeddings, None),
                             n_results=int(k), where=_json_or(where, None),
                             where_document=_json_or(where_document, None),
                             include=include)
            return _json_text(res)
        if action == "get":
            coll = client.get_collection(str(collection))
            res = coll.get(ids=ids, where=_json_or(where, None),
                           where_document=_json_or(where_document, None),
                           limit=int(limit) if limit else None,
                           offset=int(offset or 0), include=include)
            return _json_text(res)
        if action == "delete":
            coll = client.get_collection(str(collection))
            removed = coll.delete(ids=ids, where=_json_or(where, None),
                                  where_document=_json_or(where_document, None))
            return "✅ deleted %d id(s) from %s" % (len(removed), coll.name)
        if action == "count":
            return "count(%s)=%d" % (collection, client.get_collection(str(collection)).count())
        if action == "peek":
            coll = client.get_collection(str(collection))
            return _json_text(coll.peek(int(limit or 10)))
        if action == "modify":
            coll = client.get_collection(str(collection))
            coll.modify(name=name or None, metadata=_json_or(metadata, None))
            return "✅ modified → %s" % coll.name
        if action == "reset":
            client.reset()
            return "✅ chroma reset"
        if action == "demo":
            return demo()
        if action == "bench":
            return json.dumps(bench(int(n)), indent=2, ensure_ascii=False)
        if action in ("audit", "audit_tail"):
            rows = audit_tail(max(1, min(int(n or 10), 50)))
            return _json_text(rows)
        if action == "verify":
            return json.dumps(verify_audit(), ensure_ascii=False)
        return ("❌ chroma_native ops: check | stats | collections | create | "
                "get_or_create | drop | add | upsert | update | query | get | "
                "delete | count | peek | modify | reset | demo | bench | audit | verify")
    except ChromaError as exc:
        return "❌ chroma: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ chroma error: %s: %s" % (type(exc).__name__, exc)


def _json_text(obj: Any, limit: int = 12000) -> str:
    """JSON for tool output that stays parseable when it grows too big.

    Lists are halved until they fit, so a long audit tail still comes back as
    a real JSON list instead of a cut-off string.
    """
    text = json.dumps(obj, indent=2, ensure_ascii=False)
    if isinstance(obj, list):
        while len(text) > limit and len(obj) > 1:
            obj = obj[:max(1, len(obj) // 2)]
            text = json.dumps(obj, indent=2, ensure_ascii=False)
        if len(text) <= limit:
            return text
    if len(text) <= limit:
        return text
    return json.dumps({"truncated": True, "chars": len(text),
                       "preview": text[:limit]}, indent=2, ensure_ascii=False)


def _json_or(value: Any, default: Any) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return value
# --------------------------------------------------------------------------
# demo / bench
# --------------------------------------------------------------------------


def demo(verbose: bool = True) -> str:
    """Self-check the ported surface on a throwaway store."""
    import shutil
    import tempfile

    root = Path(tempfile.mkdtemp(prefix="chroma_native_demo_"))
    checks: List[tuple] = []
    try:
        client = Client(path=root / "state.json")
        coll = client.create_collection("notes", metadata={"hnsw:space": "cosine"})
        coll.add(ids=["a", "b", "c", "d"],
                 documents=[
                     "hassan laptop kharida dell xps 15",
                     "hassan works at oktimas ai as founder",
                     "weather in karachi is hot today",
                     "dell xps 15 has a 4k screen",
                 ],
                 metadatas=[{"kind": "purchase", "lang": "roman", "score": 5},
                            {"kind": "work", "lang": "english", "score": 3},
                            {"kind": "weather", "lang": "english", "score": 1},
                            {"kind": "purchase", "lang": "english", "score": 4}])
        checks.append(("count", coll.count() == 4))
        res = coll.query(query_texts=["dell xps laptop"], n_results=2)
        checks.append(("query shape", len(res["ids"]) == 1 and len(res["ids"][0]) == 2))
        checks.append(("query relevance", res["ids"][0][0] in ("a", "d")))
        checks.append(("cosine distances sorted",
                       res["distances"][0] == sorted(res["distances"][0])))
        filtered = coll.query(query_texts=["hassan"], n_results=4,
                              where={"kind": "purchase"})
        checks.append(("where filter", sorted(filtered["ids"][0]) == ["a", "d"]))
        ranged = coll.query(query_texts=["hassan"], n_results=4,
                           where={"score": {"$gte": 4}})
        checks.append(("where range", sorted(ranged["ids"][0]) == ["a", "d"]))
        boolean = coll.query(query_texts=["hassan"], n_results=4,
                             where={"$or": [{"kind": {"$eq": "work"}},
                                            {"score": {"$lt": 2}}]})
        checks.append(("where or", sorted(boolean["ids"][0]) == ["b", "c"]))
        doc_filter = coll.query(query_texts=["hassan"], n_results=4,
                                where_document={"$contains": "oktimas"})
        checks.append(("where_document", doc_filter["ids"][0] == ["b"]))
        doc_regex = coll.query(query_texts=["hassan"], n_results=4,
                               where_document={"$regex": "4k|karachi"})
        checks.append(("where_document regex",
                       sorted(doc_regex["ids"][0]) == ["c", "d"]))
        checks.append(("query include fields",
                       {"distances", "documents", "ids", "metadatas"}
                       .issubset(set(res.keys()))))
        got = coll.get(ids=["a"])
        checks.append(("get flat", got["ids"] == ["a"]
                       and got["documents"] == ["hassan laptop kharida dell xps 15"]))
        coll.upsert(ids=["a"], documents=["hassan bought a thinkpad x1"],
                    metadatas=[{"kind": "purchase", "lang": "english", "score": 6}])
        checks.append(("upsert overwrite", coll.count() == 4
                       and "thinkpad" in coll.get(ids=["a"])["documents"][0]))
        coll.update(ids=["a"], metadatas=[{"kind": "purchase", "lang": "english",
                                          "score": 7}])
        checks.append(("update metadata",
                       coll.get(ids=["a"])["metadatas"][0]["score"] == 7))
        dup_blocked = False
        try:
            coll.add(ids=["a"], documents=["again"])
        except DuplicateIDError:
            dup_blocked = True
        checks.append(("duplicate id blocked", dup_blocked))
        bad_dim = False
        try:
            coll.add(ids=["z"], embeddings=[[0.1, 0.2]])
        except ChromaError:
            bad_dim = True
        checks.append(("dimension guard", bad_dim))
        missing = client.create_collection("empty_coll")
        checks.append(("empty query", missing.query(query_texts=["x"])["ids"] == [[]]))
        removed = coll.delete(ids=["d"])
        checks.append(("delete", removed == ["d"] and coll.count() == 3))
        by_where = coll.delete(where={"kind": "weather"})
        checks.append(("delete by where", by_where == ["c"] and coll.count() == 2))
        coll.modify(name="notes2", metadata={"hnsw:space": "l2"})
        checks.append(("modify", client.get_collection("notes2").count() == 2))
        checks.append(("persisted", (root / "state.json").exists()))
        reloaded = Client(path=root / "state.json").get_collection("notes2")
        checks.append(("reload", reloaded.count() == 2))
        checks.append(("list", len(client.list_collections()) == 2))
        client.delete_collection("empty_coll")
        checks.append(("drop", client.count_collections() == 1))
        inj_calls = {"n": 0}

        def fake_ef(texts):
            inj_calls["n"] += len(texts)
            return [[1.0, 0.0, 0.0] for _ in texts]

        inj = client.create_collection("injected", embedding_function=fake_ef)
        inj.add(ids=["i1"], documents=["anything"])
        checks.append(("injected embedder", inj_calls["n"] == 1))
        checks.append(("audit chain", verify_audit()["ok"]))
        checks.append(("reset", client.reset() and client.count_collections() == 0))
        passed = sum(1 for _, ok in checks if ok)
        lines = ["🧪 CHROMA NATIVE DEMO — %d/%d checks" % (passed, len(checks))]
        for label, ok in checks:
            lines.append("   %s %s" % ("✅" if ok else "❌", label))
        return "\n".join(lines)
    except Exception as exc:
        return "❌ demo error: %s: %s" % (type(exc).__name__, exc)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def bench(n: int = 400, queries: int = 20) -> Dict[str, Any]:
    """Measure ingest and query latency on a throwaway store."""
    import random
    import shutil
    import tempfile

    n = max(10, min(int(n), 5000))
    queries = max(1, min(int(queries), 200))
    rng = random.Random(7)
    vocab = ["alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta",
             "theta", "iota", "kappa", "lambda", "mu"]
    docs = [" ".join(rng.choice(vocab) for _ in range(8)) for _ in range(n)]
    metas = [{"bucket": i % 10, "score": i % 100} for i in range(n)]
    ids = ["d%05d" % i for i in range(n)]
    root = Path(tempfile.mkdtemp(prefix="chroma_native_bench_"))
    out: Dict[str, Any] = {"docs": n, "queries": queries}
    try:
        client = Client(path=root / "state.json")
        coll = client.create_collection("bench", metadata={"hnsw:space": "cosine"})
        t0 = time.perf_counter()
        coll.add(ids=ids, documents=docs, metadatas=metas)
        out["add_ms_total"] = round((time.perf_counter() - t0) * 1000, 1)
        out["add_ms_per_doc"] = round(out["add_ms_total"] / n, 3)
        t0 = time.perf_counter()
        coll.count()
        out["count_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        t0 = time.perf_counter()
        for _ in range(queries):
            coll.query(query_texts=[rng.choice(vocab) + " " + rng.choice(vocab)],
                       n_results=5)
        out["query_ms"] = round((time.perf_counter() - t0) * 1000 / queries, 2)
        t0 = time.perf_counter()
        for _ in range(queries):
            coll.query(query_texts=["alpha beta"], n_results=5,
                       where={"bucket": {"$in": [1, 2, 3]}})
        out["filtered_query_ms"] = round((time.perf_counter() - t0) * 1000 / queries, 2)
        t0 = time.perf_counter()
        coll.get(limit=50)
        out["get50_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        out["state_mb"] = round((root / "state.json").stat().st_size / 2 ** 20, 2)
        return out
    finally:
        shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# router (``chroma_native ...``)
# --------------------------------------------------------------------------


def handle_chroma_native_command(text: str = "", raw: str = "") -> Optional[str]:
    """Master-brain route for ``chroma_native | chromadb | chroma_vec``."""
    line = str(text or "").strip()
    if not line:
        return None
    parts = line.split(maxsplit=2)
    head = parts[0].casefold()
    if head not in ("chroma_native", "chromadb", "chroma_vec", "chromanative"):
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
            rows = ["%s (%d docs)" % (c.name, c.count())
                    for c in client.list_collections()]
            return ("📚 collections: " + (", ".join(rows) if rows else "none"))
        if sub == "create":
            bits = rest.split()
            if not bits:
                return "❌ chroma_native create <name> [l2|cosine|ip]"
            space = bits[1] if len(bits) > 1 else "l2"
            coll = client.get_or_create_collection(
                bits[0], metadata={"hnsw:space": space})
            return "✅ collection %s (space=%s)" % (coll.name, space)
        if sub == "drop":
            if not rest.strip():
                return "❌ chroma_native drop <name>"
            client.delete_collection(rest.strip())
            return "✅ dropped %s" % rest.strip()
        if sub == "addtext":
            bits = rest.split(maxsplit=2)
            if len(bits) < 3:
                return "❌ chroma_native addtext <collection> <id> <text>"
            coll = client.get_collection(bits[0])
            coll.add(ids=[bits[1]], documents=[bits[2]])
            return "✅ added %s to %s (count=%d)" % (bits[1], coll.name, coll.count())
        if sub == "addjson":
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ chroma_native addjson <collection> {ids:..,documents:..}"
            payload = json.loads(bits[1])
            coll = client.get_collection(bits[0])
            coll.add(ids=payload.get("ids"), documents=payload.get("documents"),
                     metadatas=payload.get("metadatas"),
                     embeddings=payload.get("embeddings"))
            return "✅ added %d id(s) to %s" % (len(payload.get("ids") or []), coll.name)
        if sub == "query":
            bits = rest.split(maxsplit=2)
            if len(bits) < 2:
                return "❌ chroma_native query <collection> <text> [k]"
            coll = client.get_collection(bits[0])
            k = int(bits[2]) if len(bits) > 2 and bits[2].strip().isdigit() else 5
            res = coll.query(query_texts=[bits[1]], n_results=k)
            rows = ["%.4f  %s  %s" % (dist, doc_id, (doc or "")[:70])
                    for doc_id, doc, dist in zip(res["ids"][0], res["documents"][0],
                                                 res["distances"][0])]
            return "🔍 " + ("\n   ".join(rows) if rows else "no match")
        if sub == "get":
            bits = rest.split()
            if not bits:
                return "❌ chroma_native get <collection> [limit]"
            limit = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 10
            coll = client.get_collection(bits[0])
            got = coll.get(limit=limit)
            rows = ["%s  %s" % (doc_id, (doc or "")[:70])
                    for doc_id, doc in zip(got["ids"], got["documents"])]
            return "📄 " + ("\n   ".join(rows) if rows else "empty")
        if sub == "delete":
            bits = rest.split()
            if len(bits) < 2:
                return "❌ chroma_native delete <collection> <id>"
            coll = client.get_collection(bits[0])
            removed = coll.delete(ids=[bits[1]])
            return "✅ deleted %d id(s)" % len(removed)
        if sub == "count":
            if not rest.strip():
                return "❌ chroma_native count <collection>"
            coll = client.get_collection(rest.strip())
            return "count(%s)=%d" % (coll.name, coll.count())
        if sub == "peek":
            if not rest.strip():
                return "❌ chroma_native peek <collection>"
            coll = client.get_collection(rest.strip())
            return json.dumps(coll.peek(5), indent=2, ensure_ascii=False)[:6000]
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
            client.reset()
            return "✅ chroma reset"
        return ("❌ chroma_native commands: check | stats | collections | create |"
                " drop | addtext | addjson | query | get | delete | count | peek |"
                " demo | bench | audit | verify | reset")
    except ChromaError as exc:
        return "❌ chroma: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ chroma error: %s: %s" % (type(exc).__name__, exc)


def chroma_native_get_info() -> Dict[str, Any]:
    """Discovery helper used by the registry/verify tooling."""
    try:
        st = get_client().stats()
    except Exception:
        st = {"collections": 0, "documents": 0}
    return {
        "name": "Chroma (native)",
        "repo": SOURCE,
        "license": LICENSE,
        "available": True,
        "version": VERSION,
        "collections": st.get("collections", 0),
        "documents": st.get("documents", 0),
        "tools": ["chroma_native"],
        "routes": ["chroma_native", "chromadb", "chroma_vec"],
    }


__all__ = [
    "VERSION", "LICENSE", "SOURCE", "ChromaError", "DuplicateIDError",
    "NotFoundError", "HashingEmbedder", "Collection", "Client", "get_client",
    "reset_client", "distance", "similarity", "match_where",
    "match_where_document", "check_view", "stats_text", "tool_chroma_vec",
    "handle_chroma_native_command", "chroma_native_get_info", "demo", "bench",
    "audit_tail", "verify_audit",
]
