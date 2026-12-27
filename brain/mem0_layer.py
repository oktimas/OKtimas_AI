"""Mem0 native layer — stdlib-only, offline port (Apache-2.0).

Upstream: https://github.com/mem0ai/mem0

Has hashed embeddings (no model download), rule-based fact extraction with an
optional injected LLM callable, ADD/UPDATE/DELETE/NONE decisions, scoping by
user/agent/run, metadata filters, hybrid search, graph memory, JSON
persistence, and a hash-chained audit log.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/mem0ai/mem0"
LICENSE = "Apache-2.0"
TOOL_NAME = "mem0_native"
ROUTER = "mem0native"

EMBED_DIM = 64
MAX_TEXT = 4000
MAX_MEMORIES = 5000
MAX_HISTORY = 60
MAX_RESULTS = 200
MAX_ENTITY = 12

DEDUPE_THRESHOLD = 0.93
UPDATE_THRESHOLD = 0.72
CONTRADICTION_THRESHOLD = 0.45
SEARCH_THRESHOLD = 0.10

_USAGE = """mem0native check | stats | add <text> | search <query> | list | get <id>
mem0native update <id> :: <text> | delete <id> | delete_all | history <id>
mem0native users | graph <query> | config | demo | bench | audit | verify | reset
"""

DEFAULT_CONFIG = {
    "collection": "oktimas_mem0",
    "embedder": {"provider": "hash", "config": {"embedding_dims": EMBED_DIM}},
    "llm": {"provider": "rules", "config": {}},
    "vector_store": {"provider": "local", "config": {"collection_name": "oktimas_mem0"}},
    "graph_store": {"provider": "local", "config": {}},
    "history_store": {"provider": "local", "config": {}},
}

_STOPWORDS = {
    "the", "a", "an", "is", "am", "are", "was", "were", "be", "been", "being",
    "of", "to", "in", "on", "at", "for", "with", "and", "or", "but", "if",
    "as", "by", "from", "that", "this", "these", "those", "it", "its",
    "i", "you", "he", "she", "we", "they", "me", "him", "her", "us", "them",
    "my", "your", "his", "our", "their", "do", "does", "did", "so", "than",
    "then", "very", "just", "about", "into", "over", "after", "before",
}


class Mem0Error(ValueError):
    """Domain error (mirrors mem0's ValueError)."""


# --------------------------------------------------------------------------- #
# text helpers
# --------------------------------------------------------------------------- #
def _norm_text(text: str) -> str:
    s = (text or "").casefold()
    s = re.sub(r"[^\w\s']", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _stem(word: str) -> str:
    if len(word) > 3 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("es") and word[-3] in "sxzh":
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def _tokens(text: str) -> List[str]:
    out = []
    for w in _norm_text(text).split():
        w = _stem(w)
        if w and w not in _STOPWORDS:
            out.append(w)
    return out


def _token_set(text: str) -> set:
    return set(_tokens(text))


def _jaccard(a: str, b: str) -> float:
    sa, sb = _token_set(a), _token_set(b)
    if not sa and not sb:
        return 0.0
    inter = len(sa & sb)
    union = len(sa | sb)
    return inter / union if union else 0.0


def _expand_contractions(text: str) -> str:
    pairs = [
        ("don't", "do not"), ("doesn't", "does not"), ("didn't", "did not"),
        ("can't", "cannot"), ("won't", "will not"), ("isn't", "is not"),
        ("aren't", "are not"), ("wasn't", "was not"), ("weren't", "were not"),
        ("i'm", "i am"), ("it's", "it is"), ("that's", "that is"),
        ("i've", "i have"), ("i'll", "i will"), ("i'd", "i would"),
        ("'re", " are"), ("'ve", " have"), ("'ll", " will"),
    ]
    s = text or ""
    low = s.casefold()
    for src, dst in pairs:
        low = low.replace(src, dst)
    return low


def _sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+", (text or "").strip())
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        core = p.rstrip(".!?")
        if len(core) < 4:
            continue
        if len(core.split()) < 2:
            continue
        out.append(p)
    return out


_CONJ = {
    "like": "likes", "love": "loves", "hate": "hates", "want": "wants",
    "need": "needs", "work": "works", "live": "lives", "have": "has",
    "go": "goes", "do": "does", "use": "uses", "prefer": "prefers",
    "play": "plays", "read": "reads", "speak": "speaks", "study": "studies",
}


def _conj(verb: str) -> str:
    if verb in _CONJ:
        return _CONJ[verb]
    if verb.endswith("s"):
        return verb
    if verb.endswith("y") and len(verb) > 2 and verb[-2] not in "aeiou":
        return verb[:-1] + "ies"
    return verb + "s"


def _third_person(text: str, actor: Optional[str] = None) -> str:
    s = (text or "").strip()
    if not s:
        return ""
    low = s.casefold()
    if low.startswith("i "):
        rest = s[2:].strip()
        prefix = ""
        for marker in ("no longer", "do not", "does not", "did not",
                       "not", "never"):
            if rest.casefold().startswith(marker + " "):
                prefix = rest[:len(marker)] + " "
                rest = rest[len(marker) + 1:].strip()
                break
        parts = rest.split()
        if not parts:
            return actor or ""
        parts[0] = _conj(parts[0].casefold())
        body = prefix + " ".join(parts)
        if actor:
            return f"{actor} {body}"
        return body
    if low.startswith("my "):
        rest = s[3:].strip()
        if actor:
            return f"{actor}'s {rest}"
        return rest[:1].upper() + rest[1:]
    return s


def _clean_fact(text: str, actor: Optional[str] = None) -> str:
    s = _expand_contractions(text or "")
    s = _third_person(s, actor or "User")
    s = re.sub(r"\s+", " ", s).strip()
    s = s.strip(" .!?,;:\"'")
    if not s:
        return ""
    if not re.search(r"[a-zA-Z]", s):
        return ""
    return s[:1].upper() + s[1:]


def _dedupe_key(text: str) -> str:
    return _norm_text(text)


# --------------------------------------------------------------------------- #
# embeddings / similarity
# --------------------------------------------------------------------------- #
def hash_embed(text: str, dim: int = EMBED_DIM) -> List[float]:
    dim = max(1, int(dim))
    toks = _tokens(text)
    vec = [0.0] * dim
    for tok in toks:
        h = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(h[:4], "big") % dim
        sign = 1.0 if h[4] & 1 else -1.0
        vec[idx] += sign * (1.0 + 0.25 * (len(tok) % 3))
    n = math.sqrt(sum(x * x for x in vec))
    if n == 0.0:
        return [0.0] * dim
    return [x / n for x in vec]


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return sum(x * y for x, y in zip(a, b)) / (na * nb)


def _similarity(a: str, b: str) -> float:
    if _dedupe_key(a) == _dedupe_key(b):
        return 1.0
    return 0.5 * cosine(hash_embed(a), hash_embed(b)) + 0.5 * _jaccard(a, b)


# --------------------------------------------------------------------------- #
# predicates / negation / contradiction
# --------------------------------------------------------------------------- #
_PRED_PATTERNS = [
    (re.compile(r"^(?P<src>.+?)\s+works?\s+at\s+(?P<obj>.+)$", re.I), "works_at"),
    (re.compile(r"^(?P<src>.+?)\s+lives?\s+in\s+(?P<obj>.+)$", re.I), "lives_in"),
]


def _predicate(text: str) -> Optional[Tuple[str, str]]:
    s = (text or "").strip().rstrip(".!?")
    for pat, name in _PRED_PATTERNS:
        m = pat.match(s)
        if m:
            src = _norm_text(m.group("src"))
            obj = _norm_text(m.group("obj"))
            return (f"{name}|{src}", obj)
    return None


_NEG = ("no longer", "not ", "never ", "does not", "do not", "did not")


def _strip_negation(text: str) -> Tuple[str, bool]:
    s = (text or "").strip()
    low = s.casefold()
    for marker in _NEG:
        if marker in low:
            cleaned = re.sub(re.escape(marker.strip()), " ", s, flags=re.I)
            cleaned = re.sub(r"\s+", " ", cleaned).strip()
            return cleaned, True
    return s, False


def _contradiction(new: str, old: str) -> bool:
    p1, p2 = _predicate(new), _predicate(old)
    if not p1 or not p2:
        return False
    return p1[0] == p2[0] and p1[1] != p2[1]


# --------------------------------------------------------------------------- #
# fact extraction
# --------------------------------------------------------------------------- #
_FILLER = {
    "hi", "hello", "hey", "thanks", "thank you", "ok", "okay", "yes", "no",
    "bye", "good morning", "good night", "sure", "cool", "nice",
}


def rule_extract_facts(text: str, actor: Optional[str] = None) -> List[str]:
    facts: List[str] = []
    seen = set()
    for sent in _sentences(text):
        core = sent.strip()
        if core.endswith("?"):
            continue
        if _norm_text(core) in _FILLER:
            continue
        if len(_token_set(core)) == 0:
            continue
        fact = _clean_fact(core, actor)
        if not fact:
            continue
        key = _dedupe_key(fact)
        if key in seen:
            continue
        seen.add(key)
        facts.append(fact)
    return facts


def extract_facts(text: str, llm: Optional[Callable] = None,
                  actor: Optional[str] = None) -> List[str]:
    if llm is not None:
        try:
            prompt = (
                "Extract durable memory facts as JSON {\"facts\": [...]}:\n" + str(text)
            )
            raw = llm(prompt)
            if isinstance(raw, dict):
                payload = raw
            else:
                payload = json.loads(str(raw))
            facts = payload.get("facts") if isinstance(payload, dict) else None
            if isinstance(facts, list):
                out = []
                for f in facts:
                    if isinstance(f, str) and f.strip():
                        out.append(f.strip()[:MAX_TEXT])
                if out:
                    return out
        except Exception:
            pass
    return rule_extract_facts(text, actor)


def normalize_messages(messages: Any) -> List[Dict[str, str]]:
    if messages is None:
        return []
    if isinstance(messages, str):
        s = messages.strip()
        return [{"role": "user", "content": s}] if s else []
    if isinstance(messages, dict):
        content = str(messages.get("content") or "").strip()
        if not content:
            return []
        return [{"role": str(messages.get("role") or "user"), "content": content}]
    if isinstance(messages, (list, tuple)):
        out = []
        for m in messages:
            out.extend(normalize_messages(m))
        return out
    return []


# --------------------------------------------------------------------------- #
# config
# --------------------------------------------------------------------------- #
class MemoryConfig:
    def __init__(self, collection: str = "oktimas_mem0",
                 embedding_dims: int = EMBED_DIM, enable_graph: bool = False,
                 **kwargs):
        self.collection = collection or "oktimas_mem0"
        self.embedding_dims = max(8, int(embedding_dims or EMBED_DIM))
        self.enable_graph = bool(enable_graph)
        emb = kwargs.get("embedder")
        if isinstance(emb, dict):
            conf = emb.get("config")
            if isinstance(conf, dict) and conf.get("embedding_dims"):
                self.embedding_dims = max(8, int(conf["embedding_dims"]))
        self.extra = dict(kwargs)

    @classmethod
    def from_dict(cls, data: Any) -> "MemoryConfig":
        if not isinstance(data, dict):
            raise Mem0Error("config dict chahiye")
        cfg = cls()
        vs = data.get("vector_store")
        if isinstance(vs, dict):
            conf = vs.get("config")
            if isinstance(conf, dict) and conf.get("collection_name"):
                cfg.collection = str(conf["collection_name"])
        gs = data.get("graph_store")
        if isinstance(gs, dict):
            provider = str(gs.get("provider") or "").lower()
            if provider == "local":
                cfg.enable_graph = True
            elif provider in ("none", "disabled", ""):
                cfg.enable_graph = False
        emb = data.get("embedder")
        if isinstance(emb, dict):
            conf = emb.get("config")
            if isinstance(conf, dict) and conf.get("embedding_dims"):
                cfg.embedding_dims = max(8, int(conf["embedding_dims"]))
        return cfg

    def to_dict(self) -> Dict[str, Any]:
        return {
            "collection": self.collection,
            "embedder": {"provider": "hash",
                         "config": {"embedding_dims": self.embedding_dims}},
            "llm": {"provider": "rules", "config": {}},
            "vector_store": {"provider": "local",
                             "config": {"collection_name": self.collection}},
            "graph_store": {"provider": "local" if self.enable_graph else "none",
                            "config": {}},
            "history_store": {"provider": "local", "config": {}},
        }


def create_memory_config(**kwargs) -> Dict[str, Any]:
    cfg = MemoryConfig(**kwargs)
    return cfg.to_dict()


# --------------------------------------------------------------------------- #
# graph memory
# --------------------------------------------------------------------------- #
class MemoryGraph:
    RELATIONS = [
        (re.compile(r"^(?P<src>.+?)\s+works?\s+at\s+(?P<obj>.+)$", re.I), "works_at"),
        (re.compile(r"^(?P<src>.+?)\s+lives?\s+in\s+(?P<obj>.+)$", re.I), "lives_in"),
        (re.compile(r"^(?P<src>.+?)\s+likes?\s+(?P<obj>.+)$", re.I), "likes"),
        (re.compile(r"^(?P<src>.+?)\s+prefers?\s+(?P<obj>.+)$", re.I), "prefers"),
        (re.compile(r"^(?P<src>.+?)\s+uses?\s+(?P<obj>.+)$", re.I), "uses"),
    ]

    def __init__(self, store: "Memory"):
        self._store = store

    @staticmethod
    def _entities(text: str) -> List[str]:
        found = []
        for w in re.findall(r"[A-Za-z][A-Za-z0-9_.-]{2,}", text or ""):
            key = w.casefold()
            if key in _STOPWORDS:
                continue
            if key not in found:
                found.append(key)
            if len(found) >= MAX_ENTITY:
                break
        return found

    @classmethod
    def triples_for(cls, text: str) -> List[Tuple[str, str, str]]:
        s = (text or "").strip().rstrip(".!?")
        out = []
        for pat, name in cls.RELATIONS:
            m = pat.match(s)
            if m:
                src = _norm_text(m.group("src"))
                obj = _norm_text(m.group("obj"))
                if src and obj:
                    out.append((src, name, obj))
                break
        return out

    def add_fact(self, fact: str, memory_id: str) -> None:
        src_entities = []
        for src, rel, obj in self.triples_for(fact):
            src_entities.append(src)
            self._store._graph_rows.append({
                "source": src, "relation": rel, "target": obj,
                "memory_id": memory_id, "created_at": _now(),
            })

    def triples(self) -> List[Dict[str, Any]]:
        return list(self._store._graph_rows)

    def search(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        q = _norm_text(query)
        if not q:
            return []
        rows = []
        for t in self._store._graph_rows:
            text = f"{t['source']} {t['relation']} {t['target']}"
            if q in text:
                rows.append(dict(t, score=_similarity(query, text)))
        rows.sort(key=lambda r: (-r["score"], r["source"]))
        return rows[:max(1, int(limit))]

    def neighbors(self, entity: str) -> List[Dict[str, Any]]:
        e = _norm_text(entity)
        return [dict(t) for t in self._store._graph_rows
                if t["source"] == e or t["target"] == e]

    def summary(self) -> Dict[str, Any]:
        ents, rels = set(), set()
        for t in self._store._graph_rows:
            ents.add(t["source"])
            ents.add(t["target"])
            rels.add(t["relation"])
        return {"entities": len(ents), "relations": len(rels),
                "triples": len(self._store._graph_rows)}

    def clear(self) -> None:
        self._store._graph_rows = []
        self._store.save()


# --------------------------------------------------------------------------- #
# audit
# --------------------------------------------------------------------------- #
def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MEM0_AUDIT")
    if p:
        return Path(p)
    return Path(__file__).resolve().parent / "data" / "mem0_audit.jsonl"


def _audit(op: str, detail: str = "") -> None:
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
        payload = json.dumps({"op": op, "detail": detail}, sort_keys=True)
        h = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
        entry = json.dumps({"op": op, "detail": detail, "prev": prev,
                            "hash": h, "ts": _now()}, sort_keys=True)
        with ap.open("a", encoding="utf-8") as fh:
            fh.write(entry + "\n")
    except Exception:
        pass


def audit_tail(limit: int = 10) -> List[Dict[str, Any]]:
    ap = audit_path()
    if not ap.exists():
        return []
    try:
        lines = ap.read_text(encoding="utf-8").splitlines()
    except Exception:
        return []
    out = []
    for line in lines[-max(1, int(limit)):]:
        try:
            out.append(json.loads(line))
        except Exception:
            continue
    return out


def verify_audit() -> Dict[str, Any]:
    ap = audit_path()
    if not ap.exists():
        return {"ok": True, "entries": 0}
    try:
        lines = ap.read_text(encoding="utf-8").splitlines()
    except Exception:
        return {"ok": False, "entries": 0}
    prev = ""
    count = 0
    for line in lines:
        if not line.strip():
            continue
        count += 1
        try:
            e = json.loads(line)
        except Exception:
            return {"ok": False, "entries": count}
        payload = json.dumps({"op": e.get("op"), "detail": e.get("detail")},
                             sort_keys=True)
        h = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
        if e.get("prev", "") != prev or e.get("hash") != h:
            return {"ok": False, "entries": count}
        prev = h
    return {"ok": True, "entries": count}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# --------------------------------------------------------------------------- #
# filters
# --------------------------------------------------------------------------- #
def _lookup(record: Dict[str, Any], key: str) -> Any:
    if key in record:
        return record.get(key)
    meta = record.get("metadata") or {}
    return meta.get(key)


def _cmp(op: str, cur: Any, want: Any) -> bool:
    try:
        if op == "eq":
            return cur == want
        if op == "ne":
            return cur != want
        if op == "gt":
            return cur is not None and cur > want
        if op == "gte":
            return cur is not None and cur >= want
        if op == "lt":
            return cur is not None and cur < want
        if op == "lte":
            return cur is not None and cur <= want
        if op == "in":
            return cur in want if isinstance(want, (list, tuple, set)) else False
        if op == "nin":
            return cur not in want if isinstance(want, (list, tuple, set)) else True
        if op == "contains":
            return cur is not None and str(want) in str(cur)
        if op == "icontains":
            return cur is not None and str(want).casefold() in str(cur).casefold()
        if op == "startswith":
            return cur is not None and str(cur).casefold().startswith(str(want).casefold())
        if op == "exists":
            return (cur is not None) == bool(want)
    except Exception:
        return False
    return False


def _leaf(record: Dict[str, Any], key: str, op: str, want: Any) -> bool:
    return _cmp(op, _lookup(record, key), want)


def _match(record: Dict[str, Any], flt: Optional[Dict[str, Any]]) -> bool:
    if flt is None:
        return True
    if not isinstance(flt, dict):
        return False
    for combinator, mode in (("AND", "all"), ("$and", "all"),
                             ("OR", "any"), ("$or", "any")):
        if combinator in flt:
            items = flt[combinator]
            if not isinstance(items, (list, tuple)):
                return False
            if mode == "all":
                return all(_match(record, x) for x in items)
            return any(_match(record, x) for x in items)
    for combinator in ("NOT", "$not"):
        if combinator in flt:
            return not _match(record, flt[combinator])
    if set(flt.keys()) == {"key", "operator", "value"}:
        return _leaf(record, str(flt["key"]), str(flt["operator"]),
                     flt.get("value"))
    for key, value in flt.items():
        if key.startswith("$"):
            continue
        if isinstance(value, dict) and "operator" in value:
            if not _leaf(record, key, str(value["operator"]), value.get("value")):
                return False
        else:
            if not _cmp("eq", _lookup(record, key), value):
                return False
    return True


# --------------------------------------------------------------------------- #
# Memory
# --------------------------------------------------------------------------- #
class Memory:
    def __init__(self, config: Optional[MemoryConfig] = None,
                 state_path: Optional[Any] = None,
                 llm: Optional[Callable] = None):
        self.config = config or MemoryConfig()
        self.collection = self.config.collection
        self.dim = self.config.embedding_dims
        self.llm = llm
        if state_path is not None:
            self.path = Path(state_path)
        else:
            env = os.environ.get("OKTIMAS_MEM0_STATE")
            self.path = Path(env) if env else (
                Path(__file__).resolve().parent / "data" / "mem0_state.json")
        self._lock = threading.RLock()
        self._memories: Dict[str, Dict[str, Any]] = {}
        self._history: Dict[str, List[Dict[str, Any]]] = {}
        self._graph_rows: List[Dict[str, Any]] = []
        self._stats = {"add": 0, "search": 0, "get": 0, "update": 0,
                       "delete": 0, "delete_all": 0}
        self.graph = MemoryGraph(self) if self.config.enable_graph else None
        self._load()
        if not self.path.exists():
            self.save()

    # ---- persistence ---------------------------------------------------- #
    def _load(self) -> None:
        try:
            if not self.path.exists():
                return
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                self._memories = dict(raw.get("memories") or {})
                self._history = {k: list(v) for k, v in
                                 (raw.get("history") or {}).items()}
                self._graph_rows = list(raw.get("graph") or [])
                self._stats.update(raw.get("stats") or {})
        except Exception:
            self._memories, self._history, self._graph_rows = {}, {}, []

    def save(self) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(self.path.suffix + ".tmp")
            data = {
                "version": VERSION,
                "collection": self.collection,
                "memories": self._memories,
                "history": self._history,
                "graph": self._graph_rows,
                "stats": self._stats,
            }
            try:
                tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
                os.replace(tmp, self.path)
            finally:
                try:
                    if tmp.exists():
                        tmp.unlink()
                except OSError:
                    pass

    # ---- helpers -------------------------------------------------------- #
    def _vec(self, text: str) -> List[float]:
        return hash_embed(text, self.dim)

    def _match(self, record: Dict[str, Any],
               filters: Optional[Dict[str, Any]]) -> bool:
        return _match(record, filters)

    def _scope(self, user_id=None, agent_id=None, run_id=None) -> Dict[str, str]:
        scope = {}
        for key, val in (("user_id", user_id), ("agent_id", agent_id),
                         ("run_id", run_id)):
            if isinstance(val, str) and val.strip():
                scope[key] = val.strip()
        return scope

    def _in_scope(self, rec: Dict[str, Any], scope: Dict[str, str]) -> bool:
        return all(rec.get(k) == v for k, v in scope.items())

    def _scoped(self, scope: Dict[str, str]) -> List[Dict[str, Any]]:
        return [r for r in self._memories.values() if self._in_scope(r, scope)]

    def _record_event(self, memory_id: str, event: str, old: Optional[str],
                      new: Optional[str], scope: Dict[str, str],
                      role: str = "user") -> None:
        ev = {
            "id": uuid.uuid4().hex,
            "memory_id": memory_id,
            "event": event,
            "old_memory": old,
            "new_memory": new,
            "created_at": _now(),
            "updated_at": _now(),
            "actor_id": scope.get("user_id") or scope.get("agent_id") or scope.get("run_id"),
            "role": role,
        }
        trail = self._history.setdefault(memory_id, [])
        trail.append(ev)
        cap = max(1, int(MAX_HISTORY))
        if len(trail) > cap:
            del trail[0:len(trail) - cap]

    def _store_new(self, fact: str, scope: Dict[str, str],
                   metadata: Optional[Dict[str, Any]], role: str) -> str:
        mid = uuid.uuid4().hex
        rec = {
            "id": mid,
            "memory": fact,
            "user_id": scope.get("user_id"),
            "agent_id": scope.get("agent_id"),
            "run_id": scope.get("run_id"),
            "metadata": dict(metadata or {}),
            "created_at": _now(),
            "updated_at": _now(),
        }
        self._memories[mid] = rec
        self._record_event(mid, "ADD", None, fact, scope, role)
        if self.graph is not None:
            self.graph.add_fact(fact, mid)
        self._evict()
        return mid

    def _evict(self) -> None:
        cap = max(0, int(MAX_MEMORIES))
        if len(self._memories) <= cap:
            return
        ordered = sorted(self._memories.values(), key=lambda r: r["created_at"])
        for rec in ordered[:len(self._memories) - cap]:
            self._remove_record(rec["id"], record_history=False)

    def _remove_record(self, memory_id: str, record_history: bool = True,
                       scope: Optional[Dict[str, str]] = None) -> None:
        rec = self._memories.pop(memory_id, None)
        if record_history and rec is not None:
            self._record_event(memory_id, "DELETE", rec.get("memory"), None,
                               scope or {}, rec.get("role", "user"))
        if self.graph is not None:
            self._graph_rows = [t for t in self._graph_rows
                                if t.get("memory_id") != memory_id]

    # ---- add ------------------------------------------------------------ #
    def add(self, messages: Any, user_id: Optional[str] = None,
            agent_id: Optional[str] = None, run_id: Optional[str] = None,
            metadata: Optional[Dict[str, Any]] = None, infer: bool = True,
            memory_type: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        scope = self._scope(user_id, agent_id, run_id)
        if not scope:
            raise Mem0Error("user_id / agent_id / run_id me se koi ek chahiye")
        msgs = normalize_messages(messages)
        if not msgs:
            return {"results": []}
        meta = dict(metadata or {})
        if memory_type:
            meta["memory_type"] = memory_type
        actor = (scope.get("user_id") or scope.get("agent_id") or
                 scope.get("run_id"))
        actor_name = actor[:1].upper() + actor[1:] if actor else "User"

        if infer:
            joined = " ".join(m["content"] for m in msgs)
            facts = extract_facts(joined, llm=self.llm, actor=actor_name)
        else:
            facts = []
            seen = set()
            for m in msgs:
                text = m["content"].strip()[:MAX_TEXT]
                if not text:
                    continue
                key = _dedupe_key(text)
                if key in seen:
                    continue
                seen.add(key)
                facts.append(text)

        results = []
        role = msgs[0].get("role", "user") if msgs else "user"
        for fact in facts:
            fact = fact.strip()[:MAX_TEXT]
            if not fact:
                continue
            results.extend(self._decide(fact, scope, meta, role))
        if results:
            self.save()
            _audit("add", f"{len(results)} fact(s)")
        self._stats["add"] += 1
        return {"results": results}

    def _decide(self, fact: str, scope: Dict[str, str],
                meta: Dict[str, Any], role: str) -> List[Dict[str, Any]]:
        candidates = self._scoped(scope)
        best, best_sim = None, 0.0
        for rec in candidates:
            sim = _similarity(fact, rec["memory"])
            if sim > best_sim:
                best, best_sim = rec, sim
        if best is not None and best_sim >= DEDUPE_THRESHOLD:
            return [{"id": best["id"], "memory": best["memory"],
                     "event": "NONE"}]

        base, negated = _strip_negation(fact)
        if negated:
            target = None
            for rec in candidates:
                if _similarity(base, rec["memory"]) >= CONTRADICTION_THRESHOLD:
                    target = rec
                    break
            if target is not None:
                old = target["memory"]
                self._remove_record(target["id"], scope=scope)
                return [{"id": target["id"], "memory": old,
                         "event": "DELETE"}]
            mid = self._store_new(fact, scope, meta, role)
            return [{"id": mid, "memory": fact, "event": "ADD"}]

        if best is not None and _contradiction(fact, best["memory"]):
            old = best["memory"]
            self._remove_record(best["id"], scope=scope)
            mid = self._store_new(fact, scope, meta, role)
            return [{"id": best["id"], "memory": old, "event": "DELETE"},
                    {"id": mid, "memory": fact, "event": "ADD"}]

        if best is not None and best_sim >= UPDATE_THRESHOLD:
            old = best["memory"]
            best["memory"] = fact
            best["updated_at"] = _now()
            if meta:
                best.setdefault("metadata", {}).update(meta)
            self._record_event(best["id"], "UPDATE", old, fact, scope, role)
            if self.graph is not None:
                self._graph_rows = [t for t in self._graph_rows
                                    if t.get("memory_id") != best["id"]]
                self.graph.add_fact(fact, best["id"])
            return [{"id": best["id"], "memory": fact, "event": "UPDATE"}]

        mid = self._store_new(fact, scope, meta, role)
        return [{"id": mid, "memory": fact, "event": "ADD"}]

    # ---- search --------------------------------------------------------- #
    def search(self, query: str, user_id: Optional[str] = None,
               agent_id: Optional[str] = None, run_id: Optional[str] = None,
               limit: int = 5, filters: Optional[Dict[str, Any]] = None,
               threshold: float = SEARCH_THRESHOLD,
               rerank: bool = False, **kwargs) -> Dict[str, Any]:
        scope = self._scope(user_id, agent_id, run_id)
        if not scope:
            raise Mem0Error("search ke liye scope chahiye")
        q = (query or "").strip()
        if not q:
            raise Mem0Error("query khaali hai")
        qvec = self._vec(q)
        qset = _token_set(q)
        rows = []
        for rec in self._scoped(scope):
            if not _match(rec, filters):
                continue
            cos = cosine(qvec, self._vec(rec["memory"]))
            tset = _token_set(rec["memory"])
            hits = len(qset & tset) / len(qset) if qset else 0.0
            coverage = len(qset & tset) / len(tset) if tset else 0.0
            lexical = 0.6 * hits + 0.4 * coverage
            if rerank:
                score = 0.5 * cos + 0.5 * lexical
            else:
                score = 0.7 * cos + 0.3 * lexical
            if score < threshold:
                continue
            rows.append({"id": rec["id"], "memory": rec["memory"],
                         "score": round(score, 6),
                         "metadata": dict(rec.get("metadata") or {}),
                         "created_at": rec.get("created_at"),
                         "user_id": rec.get("user_id"),
                         "agent_id": rec.get("agent_id"),
                         "run_id": rec.get("run_id")})
        rows.sort(key=lambda r: (-r["score"], r["created_at"] or ""))
        seen = set()
        unique = []
        for r in rows:
            key = _dedupe_key(r["memory"])
            if key in seen:
                continue
            seen.add(key)
            unique.append(r)
        cap = max(1, min(int(limit or 5), MAX_RESULTS))
        self._stats["search"] += 1
        _audit("search", f"hits={len(unique[:cap])}")
        return {"results": unique[:cap], "count": len(unique)}

    # ---- crud ----------------------------------------------------------- #
    def get(self, memory_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        self._stats["get"] += 1
        rec = self._memories.get(memory_id)
        if rec is None:
            return None
        out = dict(rec)
        out["metadata"] = dict(rec.get("metadata") or {})
        return out

    def get_all(self, user_id: Optional[str] = None,
                agent_id: Optional[str] = None, run_id: Optional[str] = None,
                limit: Optional[int] = None,
                filters: Optional[Dict[str, Any]] = None, **kwargs) -> Dict[str, Any]:
        scope = self._scope(user_id, agent_id, run_id)
        if not scope and not filters:
            raise Mem0Error("scope ya filters chahiye")
        rows = []
        for rec in self._memories.values():
            if scope and not self._in_scope(rec, scope):
                continue
            if not _match(rec, filters):
                continue
            out = dict(rec)
            out["metadata"] = dict(rec.get("metadata") or {})
            rows.append(out)
        rows.sort(key=lambda r: (r.get("created_at") or "", r["id"]))
        total = len(rows)
        if limit is not None:
            rows = rows[:max(1, int(limit))]
        return {"results": rows, "count": total}

    def update(self, memory_id: str, data: Any, **kwargs) -> Dict[str, Any]:
        rec = self._memories.get(memory_id)
        if rec is None:
            raise Mem0Error(f"memory '{memory_id}' nahi mila")
        if isinstance(data, str):
            new_text = data.strip()
            new_meta = None
        elif isinstance(data, dict):
            new_text = data.get("memory")
            new_meta = data.get("metadata")
            if new_text is None and new_meta is None:
                raise Mem0Error("update me memory ya metadata chahiye")
            if new_text is not None:
                new_text = str(new_text).strip()
        else:
            raise Mem0Error("update data str ya dict hona chahiye")
        if new_text == "":
            raise Mem0Error("memory text khaali hai")
        old = rec["memory"]
        if new_text is not None:
            rec["memory"] = new_text[:MAX_TEXT]
        if isinstance(new_meta, dict):
            rec.setdefault("metadata", {}).update(new_meta)
        rec["updated_at"] = _now()
        scope = {k: rec[k] for k in ("user_id", "agent_id", "run_id")
                 if rec.get(k)}
        self._record_event(memory_id, "UPDATE", old, rec["memory"], scope,
                           rec.get("role", "user"))
        if self.graph is not None and new_text is not None:
            self._graph_rows = [t for t in self._graph_rows
                                if t.get("memory_id") != memory_id]
            self.graph.add_fact(rec["memory"], memory_id)
        self._stats["update"] += 1
        self.save()
        _audit("update", memory_id)
        return {"message": f"memory {memory_id} updated", "id": memory_id}

    def delete(self, memory_id: str, **kwargs) -> Dict[str, Any]:
        if memory_id not in self._memories:
            raise Mem0Error(f"memory '{memory_id}' nahi mila")
        rec = self._memories[memory_id]
        scope = {k: rec[k] for k in ("user_id", "agent_id", "run_id")
                 if rec.get(k)}
        self._remove_record(memory_id, scope=scope)
        self._stats["delete"] += 1
        self.save()
        _audit("delete", memory_id)
        return {"message": f"memory {memory_id} deleted", "id": memory_id}

    def delete_all(self, user_id: Optional[str] = None,
                   agent_id: Optional[str] = None, run_id: Optional[str] = None,
                   **kwargs) -> Dict[str, Any]:
        scope = self._scope(user_id, agent_id, run_id)
        if not scope:
            raise Mem0Error("delete_all ke liye scope chahiye")
        targets = [r["id"] for r in self._scoped(scope)]
        for mid in targets:
            self._remove_record(mid, scope=scope)
        self._stats["delete_all"] += 1
        if targets:
            self.save()
            _audit("delete_all", f"{len(targets)} deleted")
        return {"deleted": len(targets)}

    def history(self, memory_id: str, **kwargs) -> List[Dict[str, Any]]:
        return [dict(e) for e in self._history.get(memory_id, [])]

    def reset(self) -> Dict[str, Any]:
        self._memories = {}
        self._history = {}
        self._graph_rows = []
        self.save()
        _audit("reset", self.collection)
        return {"message": "reset ok"}

    def users(self) -> List[Dict[str, Any]]:
        return self._distinct("user_id")

    def agents(self) -> List[Dict[str, Any]]:
        return self._distinct("agent_id")

    def runs(self) -> List[Dict[str, Any]]:
        return self._distinct("run_id")

    def _distinct(self, key: str) -> List[Dict[str, Any]]:
        counts: Dict[str, int] = {}
        for rec in self._memories.values():
            val = rec.get(key)
            if val:
                counts[val] = counts.get(val, 0) + 1
        return [{key: k, "count": v} for k, v in sorted(counts.items())]

    def stats(self) -> Dict[str, Any]:
        return {
            "version": VERSION,
            "collection": self.collection,
            "memories": len(self._memories),
            "graph": self.graph.summary() if self.graph is not None else None,
            "stats": dict(self._stats),
            "state": str(self.path),
            "dim": self.dim,
        }


class MemoryClient(Memory):
    """Local façade mirroring mem0's platform client."""

    def __init__(self, *args, **kwargs):
        self.project = "oktimas"
        super().__init__(*args, **kwargs)

    def add(self, messages, *args, version: str = "", **kwargs):
        return super().add(messages, *args, **kwargs)

    def feedback(self, memory_id: str, value: str = "") -> Dict[str, Any]:
        if memory_id not in self._memories:
            raise Mem0Error(f"memory '{memory_id}' nahi mila")
        return self.update(memory_id, {"metadata": {"feedback": str(value)}})

    def delete_users(self, user_ids: Iterable[str]) -> Dict[str, Any]:
        total = 0
        for uid in user_ids or []:
            total += self.delete_all(user_id=uid).get("deleted", 0)
        return {"deleted": total}


# --------------------------------------------------------------------------- #
# module-level store
# --------------------------------------------------------------------------- #
_STORE: Optional[Memory] = None


def get_memory(collection: Optional[str] = None) -> Memory:
    global _STORE
    with _guard:
        if _STORE is None or (collection and _STORE.collection != collection):
            cfg = MemoryConfig(collection=collection or "oktimas_mem0",
                               enable_graph=True)
            _STORE = Memory(cfg)
        return _STORE


_guard = threading.RLock()


def reset_store_cache() -> None:
    global _STORE
    with _guard:
        _STORE = None


def reset() -> Dict[str, Any]:
    reset_store_cache()
    mem = get_memory()
    return mem.reset()


def stats() -> Dict[str, Any]:
    mem = get_memory()
    return {
        "version": VERSION,
        "collection": mem.collection,
        "module": "brain.mem0_layer",
        "features": ["add", "search", "get_all", "update", "delete",
                     "history", "graph_memory", "metadata_filters"],
        "source": SOURCE,
        "license": LICENSE,
        "tool": TOOL_NAME,
        "router": ROUTER,
        "memories": len(mem._memories),
        "dim": mem.dim,
    }


def mem0_get_info() -> Dict[str, Any]:
    return {
        "name": "Mem0",
        "version": VERSION,
        "license": LICENSE,
        "source": SOURCE,
        "module": "brain.mem0_layer",
        "tool": TOOL_NAME,
        "router": ROUTER,
        "features": ["add", "search", "get_all", "update", "delete",
                     "history", "graph_memory", "metadata_filters"],
        "usage": _USAGE,
    }


def check_view() -> str:
    info = mem0_get_info()
    lines = [
        f"MEM0 LAYER {VERSION} ({LICENSE})",
        f"module: {info['module']} | tool: {TOOL_NAME} | router: {ROUTER}",
        "features: " + ", ".join(info["features"]),
        f"state: {get_memory().path}",
    ]
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# tool + router
# --------------------------------------------------------------------------- #
def _meta_arg(metadata: Any) -> Dict[str, Any]:
    if isinstance(metadata, dict):
        return dict(metadata)
    if isinstance(metadata, str) and metadata.strip():
        try:
            val = json.loads(metadata)
            return val if isinstance(val, dict) else {}
        except Exception:
            return {}
    return {}


def tool_mem0(op: str = "check", text: str = "", query: str = "",
              user_id: str = "", agent_id: str = "", run_id: str = "",
              memory_id: str = "", metadata: Any = "", limit: int = 5,
              infer: Any = True, collection: str = "") -> str:
    try:
        op = (op or "check").strip().lower()
        mem = get_memory(collection or None)
        if op in ("check", "info", "status"):
            return check_view()
        if op == "stats":
            data = stats()
            data["name"] = "Mem0"
            return json.dumps(data)
        if op == "add":
            if not str(text).strip():
                return "❌ add ke liye text chahiye"
            uid = user_id or "hassan"
            res = mem.add(text, user_id=uid, metadata=_meta_arg(metadata),
                          infer=bool(infer))
            events = ",".join(r["event"] for r in res["results"]) or "NONE"
            return f"✅ {events} ({len(res['results'])} result)"
        if op == "search":
            q = query or text
            if not str(q).strip():
                return "❌ search ke liye query chahiye"
            uid = user_id or "hassan"
            res = mem.search(q, user_id=uid, limit=int(limit))
            if not res["results"]:
                return "nahi mila"
            lines = [f"{r['score']:.3f} {r['memory']}" for r in res["results"]]
            return "\n".join(lines)
        if op in ("list", "get_all"):
            uid = user_id or "hassan"
            res = mem.get_all(user_id=uid, limit=int(limit) if limit else None)
            return json.dumps(res)
        if op == "get":
            if not memory_id:
                return "❌ memory_id chahiye"
            rec = mem.get(memory_id)
            if rec is None:
                return f"❌ '{memory_id}' nahi mila"
            return json.dumps(rec)
        if op == "update":
            if not memory_id or not (query or text):
                return "❌ memory_id aur naya text chahiye"
            out = mem.update(memory_id, query or text)
            return "✅ " + out["message"]
        if op == "delete":
            if not memory_id:
                return "❌ memory_id chahiye"
            out = mem.delete(memory_id)
            return "✅ " + out["message"]
        if op == "delete_all":
            if not user_id:
                return "❌ delete_all ke liye user_id chahiye (safety)"
            out = mem.delete_all(user_id=user_id)
            return json.dumps(out)
        if op == "history":
            if not memory_id:
                return "❌ memory_id chahiye"
            rows = mem.history(memory_id)
            if not rows:
                return "khaali history"
            return json.dumps(rows)
        if op == "users":
            return json.dumps(mem.users())
        if op == "graph":
            if mem.graph is None:
                return "graph off hai"
            rows = mem.graph.search(query or text, limit=int(limit))
            if not rows:
                rows = mem.graph.triples()[:max(1, int(limit))]
            return json.dumps(rows)
        if op == "config":
            return json.dumps(mem.config.to_dict())
        if op == "audit":
            return json.dumps(audit_tail(int(limit)))
        if op == "verify":
            return json.dumps(verify_audit())
        if op == "reset":
            mem.reset()
            return "reset ok"
        if op == "demo":
            return json.dumps(demo())
        if op == "bench":
            return json.dumps(bench(int(limit) or 2))
        return f"❌ unknown op '{op}'"
    except Exception as e:
        return f"❌ {e}"


def handle_mem0_command(text: str = "", raw: str = "") -> Optional[str]:
    t = (text or raw or "").strip()
    if not t:
        return None
    parts = t.split()
    head = parts[0].casefold()
    if head not in ("mem0native", "mem0n", "mem0_layer", "mem0layer"):
        return None
    if len(parts) == 1:
        return tool_mem0("check")
    sub = parts[1].casefold()
    rest = parts[2:]
    if sub in ("check", "status", "info"):
        return tool_mem0("check")
    if sub == "add":
        body = " ".join(rest).strip()
        if not body:
            return "❌ add ke liye text chahiye"
        return tool_mem0("add", text=body)
    if sub == "search":
        body = " ".join(rest).strip()
        if not body:
            return "❌ search ke liye query chahiye"
        return tool_mem0("search", query=body)
    if sub in ("list", "ls"):
        return tool_mem0("list")
    if sub == "get":
        if not rest:
            return "❌ memory_id chahiye"
        return tool_mem0("get", memory_id=rest[0])
    if sub == "update":
        if "::" in t:
            left, right = t.split("::", 1)
            mid = left.split()[2] if len(left.split()) > 2 else ""
            return tool_mem0("update", memory_id=mid, query=right.strip())
        if len(rest) >= 2:
            return tool_mem0("update", memory_id=rest[0],
                             query=" ".join(rest[1:]))
        return "❌ usage: mem0native update <id> :: <text>"
    if sub in ("delete", "del"):
        if not rest:
            return "❌ memory_id chahiye"
        return tool_mem0("delete", memory_id=rest[0])
    if sub == "delete_all":
        return tool_mem0("delete_all")
    if sub == "history":
        if not rest:
            return "❌ memory_id chahiye"
        return tool_mem0("history", memory_id=rest[0])
    if sub == "users":
        return tool_mem0("users")
    if sub == "graph":
        return tool_mem0("graph", query=" ".join(rest))
    if sub == "config":
        return tool_mem0("config")
    if sub == "stats":
        return tool_mem0("stats")
    if sub == "audit":
        return tool_mem0("audit")
    if sub == "verify":
        return tool_mem0("verify")
    if sub == "reset":
        return tool_mem0("reset")
    if sub == "demo":
        return tool_mem0("demo")
    if sub == "bench":
        return tool_mem0("bench", limit=rest[0] if rest else 3)
    return f"❌ unknown sub-command '{sub}'"


# --------------------------------------------------------------------------- #
# demo / bench
# --------------------------------------------------------------------------- #
def demo() -> Dict[str, Any]:
    checks: Dict[str, Any] = {}
    try:
        import tempfile
        base = Path(tempfile.mkdtemp(prefix="oktimas_mem0_demo_"))
        cfg = MemoryConfig(collection="demo", enable_graph=True)
        m = Memory(cfg, state_path=base / "state.json")
        m.add("I like cricket. I live in Karachi.", user_id="alice")
        checks["infer"] = m.get_all(user_id="alice")["count"] == 2
        checks["search"] = bool(m.search("cricket", user_id="alice")["results"])
        m.add("I like cricket.", user_id="alice")
        checks["dedupe"] = m.get_all(user_id="alice")["count"] == 2
        m.add("I like cricket a lot.", user_id="alice")
        checks["update"] = any("lot" in r["memory"]
                               for r in m.get_all(user_id="alice")["results"])
        m.add("I work at Acme.", user_id="alice")
        m.add("I work at Globex.", user_id="alice")
        texts = [r["memory"].casefold()
                 for r in m.get_all(user_id="alice")["results"]]
        checks["contradiction"] = (not any("acme" in t for t in texts)
                                   and any("globex" in t for t in texts))
        m.add("raw demo note", user_id="alice", infer=False)
        checks["infer_false"] = any(r["memory"] == "raw demo note"
                                    for r in m.get_all(user_id="alice")["results"])
        m.add("gold demo", user_id="bob", infer=False,
              metadata={"tier": "gold"})
        checks["filters"] = m.get_all(user_id="bob",
                                      filters={"tier": "gold"})["count"] == 1
        mid = m.get_all(user_id="bob")["results"][0]["id"]
        m.update(mid, "gold demo updated")
        checks["history"] = [h["event"] for h in m.history(mid)] == ["ADD", "UPDATE"]
        checks["scoping"] = m.get_all(user_id="carol")["count"] == 0
        checks["graph"] = any(t["relation"] == "works_at"
                              for t in (m.graph.triples() if m.graph else []))
        checks["delete_all"] = m.delete_all(user_id="bob")["deleted"] >= 1
    except Exception as e:
        checks["demo_error"] = str(e)
    ok = all(v for k, v in checks.items() if not k.endswith("error"))
    return {"ok": ok, "checks": checks, "version": VERSION}


def bench(runs: int = 5) -> Dict[str, Any]:
    runs = max(1, int(runs))
    import tempfile
    base = Path(tempfile.mkdtemp(prefix="oktimas_mem0_bench_"))
    m = Memory(MemoryConfig(collection="bench", enable_graph=True),
               state_path=base / "state.json")
    t0 = time.perf_counter()
    for i in range(runs):
        m.add("benchmark %d zeta%d cricket tea item%d" % (i, i, i),
              user_id="bench", infer=False)
    add_ms = (time.perf_counter() - t0) * 1000.0 / max(1, runs)
    t1 = time.perf_counter()
    for _ in range(runs):
        m.search("cricket", user_id="bench")
    search_ms = (time.perf_counter() - t1) * 1000.0 / max(1, runs)
    return {
        "runs": runs,
        "memories": m.get_all(user_id="bench")["count"],
        "add_ms_per_op": round(add_ms, 3),
        "search_ms_per_q": round(search_ms, 3),
        "dim": m.dim,
    }


def run_op(op: str = "check", **kwargs) -> str:
    return tool_mem0(op, **kwargs)
