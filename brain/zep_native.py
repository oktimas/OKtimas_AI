"""
ZEP NATIVE — offline stdlib port of Zep's temporal memory layer.

Zep (getzep/zep, Apache-2.0) turns chat sessions into a temporal knowledge
graph: messages become episodes, episodes yield facts, facts carry
``valid_at`` / ``invalid_at`` windows, and contradictions invalidate older
facts instead of overwriting them. This port reproduces that model with no
server, no Graphiti stack, no Neo4j, no LLM and no network:

    from brain.zep_native import Memory
    mem = Memory()
    mem.add_session("chat-1", user_id="hassan")
    mem.add("chat-1", [{"role": "user",
                        "content": "I work at OKTIMAS as an AI engineer."}])
    mem.search("chat-1", "where do I work?")
    mem.get_facts("chat-1", valid_only=True)

Everything is one atomically-written JSON file. Fact extraction is
deterministic rule-based (subject → relation → object); embeddings are a
signed-blake2b hashing embedder. Both are injectable so a real model can be
dropped in later without touching the storage or the API.

Honest scope
------------
- No LLM fact extraction. Zep's Graphiti pipeline uses an LLM; here a fixed
  relation table extracts facts, so novel phrasings are missed rather than
  guessed. An extractor callable can be injected to change that.
- No Neo4j, no community detection, no cross-session graph merging beyond the
  session's own nodes/edges, no reranker service.
- Summaries are extractive (deterministic), not LLM written.

Registry tool: ``zep_native``. Router: ``zepnative | zep_native | zep_layer``.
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
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0-oktimas-port"
LICENSE = "Apache-2.0"
SOURCE = "getzep/zep"

# search scopes (Zep's memory.search(search_scope=...))
MESSAGES = "messages"
SUMMARY = "summary"
FACTS = "facts"
# search types
SIMILARITY = "similarity"
MMR = "mmr"

EMBED_DIM = 128


class ZepError(Exception):
    """Any invalid Zep operation."""


class SessionNotFoundError(ZepError):
    """Session name is unknown."""


class FactNotFoundError(ZepError):
    """Fact uuid is unknown."""


# --------------------------------------------------------------------------
# time helpers
# --------------------------------------------------------------------------


def _now() -> float:
    return time.time()


def _iso(stamp: Any) -> Optional[str]:
    if stamp is None:
        return None
    if isinstance(stamp, str):
        return stamp
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(float(stamp)))
    except Exception:
        return None


def _stamp(value: Any) -> Optional[float]:
    """Accept epoch seconds, ISO-8601 text or None."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d"):
        try:
            return time.mktime(time.strptime(text, fmt)) - time.timezone
        except Exception:
            continue
    try:
        return float(text)
    except Exception:
        raise ZepError("cannot parse timestamp %r" % (value,))


# --------------------------------------------------------------------------
# text + embedding helpers
# --------------------------------------------------------------------------

_WORD_RE = re.compile(r"[a-z0-9]+")
_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_STOPWORDS = frozenset("""
a an and are as at be been but by for from had has have he her him his i if in
into is it its me my of on or our she so that the their them then there these
they this to was we were what when where which who why will with you your
""".split())


def tokens(text: str) -> List[str]:
    return _WORD_RE.findall(str(text or "").casefold())


def sentences(text: str) -> List[str]:
    return [part.strip() for part in _SPLIT_RE.split(str(text or "").strip())
            if part.strip()]


def embed(text: str, dim: int = EMBED_DIM) -> List[float]:
    """Deterministic signed-blake2b embedding (word + bigram + char trigram)."""
    dim = max(8, int(dim))
    vec = [0.0] * dim

    def bump(token: str, weight: float) -> None:
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        value = int.from_bytes(digest, "big")
        sign = 1.0 if (value >> 63) & 1 else -1.0
        vec[value % dim] += sign * weight

    words = tokens(text)
    for word in words:
        if word in _STOPWORDS:
            continue
        bump("w:" + word, 1.0)
        if len(word) > 3:
            for index in range(len(word) - 2):
                bump("c:" + word[index:index + 3], 0.35)
    for left, right in zip(words, words[1:]):
        bump("b:%s_%s" % (left, right), 0.6)
    norm = math.sqrt(sum(value * value for value in vec)) or 1.0
    return [round(value / norm, 6) for value in vec]


def cosine(left: Sequence[float], right: Sequence[float]) -> float:
    if not left or not right:
        return 0.0
    size = min(len(left), len(right))
    dot = sum(left[i] * right[i] for i in range(size))
    lnorm = math.sqrt(sum(value * value for value in left[:size])) or 1.0
    rnorm = math.sqrt(sum(value * value for value in right[:size])) or 1.0
    return dot / (lnorm * rnorm)


def bm25(query: str, docs: Sequence[Tuple[str, str]], k1: float = 1.2,
         b: float = 0.75) -> Dict[str, float]:
    if not docs:
        return {}
    prepared = [(doc_id, tokens(text)) for doc_id, text in docs]
    lengths = [len(parts) for _, parts in prepared] or [0]
    avgdl = (sum(lengths) / len(lengths)) or 1.0
    terms = {term for term in tokens(query) if term not in _STOPWORDS}
    if not terms:
        return {}
    total = len(prepared)
    df: Dict[str, int] = {term: 0 for term in terms}
    for _, parts in prepared:
        present = set(parts)
        for term in terms:
            if term in present:
                df[term] += 1
    scores: Dict[str, float] = {}
    for (doc_id, parts), length in zip(prepared, lengths):
        counts: Dict[str, int] = {}
        for token in parts:
            if token in terms:
                counts[token] = counts.get(token, 0) + 1
        score = 0.0
        for term, freq in counts.items():
            idf = math.log(1.0 + (total - df[term] + 0.5) / (df[term] + 0.5))
            denom = freq + k1 * (1 - b + b * (length / avgdl))
            score += idf * (freq * (k1 + 1)) / (denom or 1.0)
        if score:
            scores[doc_id] = score
    return scores


def mmr_select(items: Sequence[Tuple[str, List[float], float]], limit: int,
               lam: float = 0.5) -> List[Tuple[str, float]]:
    """Greedy maximal-marginal-relevance over (id, vector, relevance) triples."""
    pool = list(items)
    picked: List[Tuple[str, float]] = []
    picked_vectors: List[List[float]] = []
    while pool and len(picked) < max(0, int(limit)):
        best_index = 0
        best_score = None
        for index, (_, vector, relevance) in enumerate(pool):
            overlap = max((cosine(vector, chosen)
                           for chosen in picked_vectors), default=0.0)
            score = float(lam) * relevance - (1.0 - float(lam)) * overlap
            if best_score is None or score > best_score:
                best_score = score
                best_index = index
        doc_id, vector, _relevance = pool.pop(best_index)
        picked.append((doc_id, round(float(best_score), 6)))
        picked_vectors.append(vector)
    return picked


# --------------------------------------------------------------------------
# rule-based fact extraction
# --------------------------------------------------------------------------

# relation keyword -> canonical predicate (Zep keeps a free-form ``fact`` text,
# so the canonical predicate is only used for contradiction detection).
_RELATIONS: Tuple[Tuple[str, str], ...] = (
    ("no longer works at", "works_at"),
    ("no longer works for", "works_at"),
    ("is working at", "works_at"),
    ("works at", "works_at"),
    ("work at", "works_at"),
    ("works for", "works_at"),
    ("work for", "works_at"),
    ("worked at", "works_at"),
    ("lives in", "lives_in"),
    ("live in", "lives_in"),
    ("lived in", "lives_in"),
    ("moved to", "lives_in"),
    ("move to", "lives_in"),
    ("moved from", "lives_in"),
    ("is from", "lives_in"),
    ("was born in", "born_in"),
    ("born in", "born_in"),
    ("is allergic to", "allergic_to"),
    ("am allergic to", "allergic_to"),
    ("is married to", "married_to"),
    ("married to", "married_to"),
    ("is friends with", "friend_of"),
    ("has a child named", "parent_of"),
    ("is the parent of", "parent_of"),
    ("is learning", "learning"),
    ("am learning", "learning"),
    ("studies", "learning"),
    ("study", "learning"),
    ("bought", "bought"),
    ("purchased", "bought"),
    ("owns", "owns"),
    ("own", "owns"),
    ("likes", "likes"),
    ("like", "likes"),
    ("loves", "likes"),
    ("love", "likes"),
    ("prefers", "likes"),
    ("prefer", "likes"),
    ("enjoys", "likes"),
    ("enjoy", "likes"),
    ("hates", "dislikes"),
    ("hate", "dislikes"),
    ("dislikes", "dislikes"),
    ("dislike", "dislikes"),
    ("wants to", "wants"),
    ("want to", "wants"),
    ("plans to", "plans"),
    ("plan to", "plans"),
    ("speaks", "speaks"),
    ("speak", "speaks"),
    ("uses", "uses"),
    ("use", "uses"),
    ("is", "is"),
    ("are", "is"),
    ("was", "is"),
    ("am", "is"),
)

_PRONOUNS = {"i", "im", "i'm", "me", "mine", "myself", "he", "she", "they",
             "him", "her", "them", "we", "us"}
_POSSESSIVE = {"my", "mine", "our"}
_FILLERS = {"actually", "also", "so", "and", "but", "well", "basically", "then",
            "now", "today", "oh", "yeah", "yes", "ok", "okay", "hmm", "anyway"}
_ARTICLES = {"a", "an", "the"}
_MAX_SUBJECT_WORDS = 5
_MAX_OBJECT_WORDS = 12
_PUNCT_RE = re.compile(r"[.,;:!?\"'()\[\]]+$")
_CUTS = (" as ", " and ", " but ", " because ", " which ", " while ", ",", ";",
         " - ", " so that ")
_TRAILING = {"now", "today", "currently", "anymore"}


def _clean_object(text: str) -> str:
    text = str(text or "").strip()
    lower = text.casefold()
    for cut in _CUTS:
        index = lower.find(cut)
        if index > 0:
            text = text[:index]
            lower = text.casefold()
    text = _PUNCT_RE.sub("", text).strip()
    words = [word for word in text.split() if word.casefold() not in _ARTICLES]
    while words and _PUNCT_RE.sub("", words[-1]).casefold() in _TRAILING:
        words.pop()
    return " ".join(words[:_MAX_OBJECT_WORDS]).strip()


_CLAUSE_RE = re.compile(r"(?i)\s+(?:aur|and|lekin|but|magar|phir|then)\s+|"r"[,;،]\s*")


def _trim_clause(text: str) -> str:
    """Last clause only — 'X bana raha hoon aur Python 3.15' → 'Python 3.15'.

    Without this the deterministic extractor glues two clauses together and
    invents entities like "raha hoon aur Python 3.15".
    """
    parts = [part for part in _CLAUSE_RE.split(str(text or "")) if part.strip()]
    return parts[-1].strip() if parts else ""


def _clean_subject(text: str, speaker: str) -> str:
    words = [word for word in str(text or "").strip().split()
             if word.casefold() not in _ARTICLES]
    while words and _PUNCT_RE.sub("", words[0]).casefold() in _FILLERS:
        words.pop(0)
    words = words[-_MAX_SUBJECT_WORDS:]
    if not words:
        return speaker
    first = _PUNCT_RE.sub("", words[0]).casefold()
    if first in _PRONOUNS:
        return speaker
    if first in _POSSESSIVE:
        rest = " ".join(_PUNCT_RE.sub("", word) for word in words[1:]).strip()
        return "%s's %s" % (speaker, rest) if rest else speaker
    subject = _PUNCT_RE.sub("", " ".join(words)).strip()
    return subject or speaker


def extract_facts(text: str, speaker: str = "user") -> List[Dict[str, str]]:
    """Deterministic (subject, predicate, object, fact) extraction.

    Sentences are scanned left to right for the first known relation keyword;
    the words before it become the subject, the words after it the object.
    Messages with no known relation yield no facts — silence beats invention.
    """
    found: List[Dict[str, str]] = []
    seen = set()
    for sentence in sentences(text):
        lower = sentence.casefold()
        for keyword, predicate in _RELATIONS:
            index = lower.find(keyword)
            if index < 0:
                continue
            if index > 0 and lower[index - 1].isalnum():
                continue
            after = sentence[index + len(keyword):]
            if after and after[0].isalnum():
                continue
            subject = _clean_subject(_trim_clause(sentence[:index]), speaker)
            obj = _clean_object(after)
            if len(obj) < 2 or not subject:
                continue
            fact = "%s %s %s" % (subject, keyword, obj)
            key = (subject.casefold(), predicate, obj.casefold())
            if key in seen:
                continue
            seen.add(key)
            found.append({"subject": subject, "predicate": predicate,
                          "object": obj, "fact": fact})
            break
    return found


def _speaker_of(message: Dict[str, Any], session: Dict[str, Any]) -> str:
    name = str(message.get("name") or "").strip()
    if name:
        return name
    role = str(message.get("role") or message.get("role_type") or "user").casefold()
    if role in ("user", "human"):
        return str(session.get("user_id") or "user")
    return str(message.get("name") or role or "assistant")


# --------------------------------------------------------------------------
# persistence + audit
# --------------------------------------------------------------------------


def _data_dir() -> Path:
    return Path(__file__).resolve().parent / "data"


def _state_path() -> Path:
    env = os.environ.get("OKTIMAS_ZEP_NATIVE_STATE")
    return Path(env) if env else _data_dir() / "zep_native_state.json"


def _audit_path() -> Path:
    env = os.environ.get("OKTIMAS_ZEP_AUDIT")
    return Path(env) if env else _data_dir() / "zep_native_audit.jsonl"


def _blank_state() -> Dict[str, Any]:
    return {"version": VERSION, "created": round(_now(), 3), "sessions": {}}


def _atomic_write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(payload, encoding="utf-8")
    os.replace(tmp, path)


_AUDIT_LOCK = threading.RLock()
_AUDIT_HASH: Dict[str, str] = {}


def _audit(op: str, **fields: Any) -> None:
    try:
        path = _audit_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with _AUDIT_LOCK:
            prev = _AUDIT_HASH.get(str(path), "")
            if not prev and path.exists():
                try:
                    for line in reversed(path.read_text(encoding="utf-8").splitlines()):
                        if line.strip():
                            prev = json.loads(line).get("hash", "")
                            break
                except Exception:
                    prev = ""
            detail = {}
            for key, value in fields.items():
                if isinstance(value, str):
                    detail[key] = value if len(value) <= 60 else value[:57] + "..."
                elif isinstance(value, (list, tuple)):
                    detail[key] = "[%d]" % len(value)
                elif isinstance(value, dict):
                    detail[key] = "{%d}" % len(value)
                else:
                    detail[key] = value
            record = {"ts": round(_now(), 3), "tool": "zep_native", "op": op,
                      "prev": prev, "detail": detail}
            payload = json.dumps(record, sort_keys=True, ensure_ascii=False)
            record["hash"] = hashlib.sha256((prev + payload).encode("utf-8")).hexdigest()
            with path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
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
            if not line.strip():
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
            record = json.loads(line)
            payload = json.dumps({key: value for key, value in record.items()
                                  if key != "hash"}, sort_keys=True,
                                ensure_ascii=False)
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
# session model
# --------------------------------------------------------------------------


def _new_session(name: str, user_id: str, metadata: Any) -> Dict[str, Any]:
    stamp = _now()
    return {
        "name": name,
        "user_id": user_id,
        "created_at": stamp,
        "updated_at": stamp,
        "metadata": dict(metadata or {}),
        "messages": [],
        "next_message_id": 1,
        "facts": {},
        "nodes": {},
        "edges": [],
        "summary": {"content": "", "message_count": 0, "updated_at": None},
    }


class Memory:
    """Zep-compatible memory: sessions → episodes → temporal facts → graph."""

    def __init__(self, path: Any = None, embedder: Optional[Callable[[str], List[float]]] = None,
                 extractor: Optional[Callable[[str, str], List[Dict[str, str]]]] = None,
                 summarizer: Optional[Callable[[List[Dict[str, Any]]], Optional[str]]] = None,
                 use_llm: bool = False) -> None:
        self.path = Path(path) if path else _state_path()
        self._lock = threading.RLock()
        self._cache: Optional[Dict[str, Any]] = None
        self._stamp: Any = None
        self.embedder = embedder
        self.summarizer = summarizer
        self.extractor = extractor
        if use_llm and self.extractor is None:
            try:
                from brain.dahl_client import llm_extractor as _dahl_ext
                self.extractor = _dahl_ext
            except Exception:
                self.extractor = None
        if use_llm and self.summarizer is None:
            try:
                from brain.dahl_client import default_client as _dc
                self.summarizer = _dc().summarize
            except Exception:
                self.summarizer = None
        self._embed_cache: Dict[str, List[float]] = {}

    # ---- persistence ---------------------------------------------------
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
            if not isinstance(state, dict) or "sessions" not in state:
                raise ValueError("bad state")
        except Exception:
            state = _blank_state()
        state.setdefault("sessions", {})
        state.setdefault("version", VERSION)
        self._cache = state
        self._stamp = stamp
        return state

    def _save(self, state: Dict[str, Any]) -> None:
        _atomic_write(self.path, json.dumps(state, ensure_ascii=False,
                                            separators=(",", ":")))
        self._cache = state
        self._stamp = self._file_stamp()

    def reset(self) -> None:
        with self._lock:
            self._save(_blank_state())
        _audit("reset")

    # ---- session CRUD --------------------------------------------------
    def _session(self, state: Dict[str, Any], name: str) -> Dict[str, Any]:
        session = state["sessions"].get(str(name))
        if session is None:
            raise SessionNotFoundError("session not found: %s" % name)
        return session

    def add_session(self, name: str, user_id: str = "", metadata: Any = None
                    ) -> Dict[str, Any]:
        name = str(name or "").strip()
        if not name:
            raise ZepError("session name is required")
        with self._lock:
            state = self._load()
            if name not in state["sessions"]:
                state["sessions"][name] = _new_session(name, str(user_id or ""),
                                                       metadata)
                self._save(state)
                _audit("add_session", session=name, user_id=user_id)
            else:
                session = state["sessions"][name]
                if metadata:
                    session["metadata"].update(dict(metadata))
                if user_id:
                    session["user_id"] = str(user_id)
                session["updated_at"] = _now()
                self._save(state)
            return self._public_session(state["sessions"][name])

    def get_session(self, name: str) -> Dict[str, Any]:
        return self._public_session(self._session(self._load(), name))

    def list_sessions(self) -> List[Dict[str, Any]]:
        state = self._load()
        return [self._public_session(session)
                for _, session in sorted(state["sessions"].items())]

    def _public_session(self, session: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "session_id": session["name"],
            "user_id": session.get("user_id", ""),
            "created_at": _iso(session["created_at"]),
            "updated_at": _iso(session["updated_at"]),
            "metadata": dict(session.get("metadata") or {}),
            "message_count": len(session["messages"]),
            "fact_count": len([fact for fact in session["facts"].values()
                               if not fact.get("invalid_at")]),
            "node_count": len(session["nodes"]),
            "edge_count": len(session.get("edges") or []),
        }

    def delete_session(self, name: str) -> bool:
        with self._lock:
            state = self._load()
            if str(name) not in state["sessions"]:
                return False
            del state["sessions"][str(name)]
            self._save(state)
        _audit("delete_session", session=name)
        return True

    # ---- episodes ------------------------------------------------------
    def add(self, session_id: str, messages: Any,
            return_context: bool = False) -> Dict[str, Any]:
        """Append messages, extract facts, invalidate contradicted ones."""
        if isinstance(messages, dict):
            messages = [messages]
        if not isinstance(messages, (list, tuple)) or not messages:
            raise ZepError("add needs at least one message")
        created: List[Dict[str, Any]] = []
        new_facts: List[Dict[str, Any]] = []
        invalidated: List[Dict[str, Any]] = []
        with self._lock:
            state = self._load()
            session = self._session(state, session_id)
            for raw in messages:
                if not isinstance(raw, dict):
                    raise ZepError("each message must be a dict")
                content = str(raw.get("content") or raw.get("message") or "").strip()
                if not content:
                    raise ZepError("message content is required")
                speaker = _speaker_of(raw, session)
                stamp = _stamp(raw.get("created_at") or raw.get("timestamp")) or _now()
                message = {
                    "id": int(session["next_message_id"]),
                    "role": str(raw.get("role") or raw.get("role_type") or "user"),
                    "role_type": str(raw.get("role") or raw.get("role_type") or "user"),
                    "name": speaker,
                    "content": content,
                    "created_at": stamp,
                    "metadata": dict(raw.get("metadata") or {}),
                    "uuid": uuid.uuid4().hex,
                }
                session["next_message_id"] += 1
                session["messages"].append(message)
                created.append(message)
                facts = self._extract(content, speaker)
                for fact in facts:
                    record, replaced = self._ingest_fact(session, fact, stamp,
                                                         message["uuid"])
                    new_facts.append(record)
                    invalidated.extend(replaced)
            session["updated_at"] = _now()
            session["summary"]["updated_at"] = None
            self._save(state)
            payload: Dict[str, Any] = {
                "messages": [self._public_message(message) for message in created],
                "facts": [self._public_fact(fact) for fact in new_facts],
                "invalidated": [self._public_fact(fact) for fact in invalidated],
            }
            if return_context:
                payload["context"] = self.build_context(session_id)
        _audit("add", session=session_id, messages=len(created),
               facts=len(new_facts), invalidated=len(invalidated))
        return payload

    def _embed(self, text: str) -> List[float]:
        key = str(text or "")
        cached = self._embed_cache.get(key)
        if cached is None:
            cached = (self.embedder or embed)(key)
            if len(self._embed_cache) > 20000:
                self._embed_cache.clear()
            self._embed_cache[key] = cached
        return cached

    def _extract(self, content: str, speaker: str) -> List[Dict[str, str]]:
        facts: List[Dict[str, str]] = []
        extractor_failed = False
        if self.extractor is not None:
            try:
                facts = list(self.extractor(content, speaker) or [])
            except Exception:
                facts = []
                extractor_failed = True
        # An explicitly injected extractor that raises is swallowed, but must
        # not silently fall back to rule facts: callers can then tell that the
        # custom extractor produced nothing (see ExtractTests).
        if extractor_failed:
            return []
        # hybrid: always also run the deterministic rule extractor so a weak /
        # unavailable LLM never loses facts; dedupe happens downstream.
        try:
            rule = extract_facts(content, speaker)
        except Exception:
            rule = []
        if not facts:
            return rule
        # The LLM produced real triples, so they are the authority. Mixing the
        # deterministic rules on top duplicated facts on compound sentences
        # ("... bana raha hoon aur Python 3.15 use karta hoon" became a second
        # fact with the garbled subject "raha hoon aur Python 3.15"). Rules
        # stay the fallback for a weak/unavailable LLM, never an addition.
        return facts

    def _ingest_fact(self, session: Dict[str, Any], fact: Dict[str, str],
                     stamp: float, episode_uuid: str
                     ) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
        invalidated: List[Dict[str, Any]] = []
        subject = fact["subject"]
        predicate = fact["predicate"]
        obj = fact["object"]
        existing = None
        for candidate in session["facts"].values():
            if candidate.get("invalid_at"):
                continue
            if (candidate["subject"].casefold() == subject.casefold()
                    and candidate["predicate"] == predicate
                    and candidate["object"].casefold() == obj.casefold()):
                existing = candidate
                break
        if existing is not None:
            existing["mentions"] = int(existing.get("mentions", 1)) + 1
            existing["last_seen_at"] = stamp
            episodes = existing.setdefault("episodes", [])
            if episode_uuid not in episodes:
                episodes.append(episode_uuid)
            # a repeated mention strengthens the graph edge as well
            self._link_nodes(session, subject, obj, predicate, stamp)
            return existing, invalidated
        for candidate in session["facts"].values():
            if candidate.get("invalid_at"):
                continue
            if (candidate["subject"].casefold() == subject.casefold()
                    and candidate["predicate"] == predicate):
                candidate["invalid_at"] = stamp
                candidate["expired_at"] = stamp
                candidate["invalidated_by"] = episode_uuid
                invalidated.append(candidate)
        record = {
            "uuid": uuid.uuid4().hex,
            # LLM extractors return {subject, predicate, object} with no
            # pre-rendered "fact" string; rule extractors include one.
            "fact": fact.get("fact") or "%s %s %s" % (subject, predicate, obj),
            "subject": subject,
            "predicate": predicate,
            "object": obj,
            "created_at": stamp,
            "valid_at": stamp,
            "invalid_at": None,
            "expired_at": None,
            "mentions": 1,
            "last_seen_at": stamp,
            "episodes": [episode_uuid],
            "metadata": {},
        }
        session["facts"][record["uuid"]] = record
        self._link_nodes(session, subject, obj, predicate, stamp)
        return record, invalidated

    def _node(self, session: Dict[str, Any], name: str,
              stamp: float) -> Dict[str, Any]:
        key = name.casefold()
        for node in session["nodes"].values():
            if node["key"] == key:
                return node
        node = {"uuid": uuid.uuid4().hex, "name": name, "key": key,
                "labels": [], "created_at": stamp, "attributes": {},
                "mentions": 0}
        session["nodes"][node["uuid"]] = node
        return node

    def _link_nodes(self, session: Dict[str, Any], subject: str, obj: str,
                    predicate: str, stamp: float) -> None:
        left = self._node(session, subject, stamp)
        right = self._node(session, obj, stamp)
        left["mentions"] = int(left.get("mentions", 0)) + 1
        right["mentions"] = int(right.get("mentions", 0)) + 1
        edges = session.setdefault("edges", [])
        for edge in edges:
            if (edge["source"] == left["uuid"] and edge["target"] == right["uuid"]
                    and edge["relation"] == predicate):
                edge["weight"] = round(float(edge.get("weight", 1.0)) + 1.0, 3)
                edge["last_seen_at"] = stamp
                return
        edges.append({"uuid": uuid.uuid4().hex, "source": left["uuid"],
                      "target": right["uuid"], "relation": predicate,
                      "name": predicate, "weight": 1.0, "created_at": stamp,
                      "last_seen_at": stamp})

    def _public_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "uuid": message["uuid"],
            "id": message["id"],
            "role": message["role"],
            "role_type": message.get("role_type", message["role"]),
            "name": message.get("name", ""),
            "content": message["content"],
            "created_at": _iso(message["created_at"]),
            "metadata": dict(message.get("metadata") or {}),
        }

    def _public_fact(self, fact: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "uuid": fact["uuid"],
            "fact": fact.get("fact") or "%s %s %s" % (
                fact["subject"], fact["predicate"], fact["object"]),
            "subject": fact["subject"],
            "predicate": fact["predicate"],
            "object": fact["object"],
            "valid_at": _iso(fact.get("valid_at")),
            "invalid_at": _iso(fact.get("invalid_at")),
            "expired_at": _iso(fact.get("expired_at")),
            "created_at": _iso(fact.get("created_at")),
            "last_seen_at": _iso(fact.get("last_seen_at")),
            "mentions": int(fact.get("mentions", 1)),
            "episodes": list(fact.get("episodes") or []),
            "valid": not fact.get("invalid_at"),
        }

    def get(self, session_id: str, lastn: Optional[int] = None,
            since: Any = None) -> List[Dict[str, Any]]:
        session = self._session(self._load(), session_id)
        messages = list(session["messages"])
        if since is not None:
            stamp = _stamp(since)
            messages = [message for message in messages
                        if float(message["created_at"]) >= float(stamp)]
        if lastn:
            messages = messages[-max(0, int(lastn)):]
        return [self._public_message(message) for message in messages]

    # ---- facts ---------------------------------------------------------
    def add_fact(self, session_id: str, fact: Any = "", subject: str = "",
                 predicate: str = "is", object: str = "", valid_at: Any = None,
                 metadata: Any = None) -> Dict[str, Any]:
        """Manual fact insertion (Zep's graph API equivalent)."""
        if isinstance(fact, dict):
            subject = subject or str(fact.get("subject") or "")
            predicate = fact.get("predicate") or predicate or "is"
            object = object or str(fact.get("object") or "")
            fact = fact.get("fact") or ""
        subject = str(subject or "").strip()
        object = str(object or "").strip()
        if not subject or not object:
            raise ZepError("add_fact needs subject and object")
        stamp = _stamp(valid_at) or _now()
        text = str(fact or "").strip() or "%s %s %s" % (subject,
                                                        str(predicate).replace("_", " "),
                                                        object)
        with self._lock:
            state = self._load()
            session = self._session(state, session_id)
            record, invalidated = self._ingest_fact(
                session, {"subject": subject, "predicate": str(predicate),
                          "object": object, "fact": text}, stamp, "manual")
            if metadata:
                record["metadata"] = dict(metadata)
            session["updated_at"] = _now()
            self._save(state)
            payload = self._public_fact(record)
            payload["invalidated"] = [self._public_fact(item)
                                      for item in invalidated]
        _audit("add_fact", session=session_id, subject=subject, obj=object)
        return payload

    def invalidate_fact(self, session_id: str, fact_uuid: str,
                        at: Any = None) -> Dict[str, Any]:
        stamp = _stamp(at) or _now()
        with self._lock:
            state = self._load()
            session = self._session(state, session_id)
            fact = session["facts"].get(str(fact_uuid))
            if fact is None:
                raise FactNotFoundError("fact not found: %s" % fact_uuid)
            if not fact.get("invalid_at"):
                fact["invalid_at"] = stamp
                fact["expired_at"] = stamp
            self._save(state)
            payload = self._public_fact(fact)
        _audit("invalidate_fact", session=session_id, fact=fact_uuid)
        return payload

    def get_facts(self, session_id: str, valid_only: bool = True,
                  limit: Optional[int] = None, order: str = "timeline",
                  subject: str = "") -> List[Dict[str, Any]]:
        session = self._session(self._load(), session_id)
        facts = list(session["facts"].values())
        if valid_only:
            facts = [fact for fact in facts if not fact.get("invalid_at")]
        if subject:
            wanted = subject.casefold()
            facts = [fact for fact in facts
                     if fact["subject"].casefold() == wanted]
        if order == "recent":
            facts.sort(key=lambda fact: fact.get("created_at") or 0, reverse=True)
        elif order == "mentions":
            facts.sort(key=lambda fact: (-int(fact.get("mentions", 1)),
                                         fact.get("valid_at") or 0))
        else:
            facts.sort(key=lambda fact: (fact.get("valid_at") or 0,
                                         fact["uuid"]))
        if limit:
            facts = facts[:max(0, int(limit))]
        return [self._public_fact(fact) for fact in facts]

    def timeline(self, session_id: str) -> List[Dict[str, Any]]:
        session = self._session(self._load(), session_id)
        events: List[Dict[str, Any]] = []
        for fact in session["facts"].values():
            events.append({"at": fact.get("valid_at"), "kind": "fact_valid",
                           "uuid": fact["uuid"], "text": fact["fact"]})
            if fact.get("invalid_at"):
                events.append({"at": fact["invalid_at"], "kind": "fact_invalid",
                               "uuid": fact["uuid"], "text": fact["fact"]})
        for message in session["messages"]:
            events.append({"at": message["created_at"], "kind": "message",
                           "uuid": message["uuid"],
                           "text": "%s: %s" % (message.get("name", ""),
                                               message["content"])})
        events.sort(key=lambda event: (event["at"] or 0, event["kind"]))
        return [dict(event, at=_iso(event["at"])) for event in events]

    # ---- graph ---------------------------------------------------------
    def get_nodes(self, session_id: str) -> List[Dict[str, Any]]:
        session = self._session(self._load(), session_id)
        nodes = sorted(session["nodes"].values(),
                       key=lambda node: (-int(node.get("mentions", 0)),
                                         node["name"].casefold()))
        return [{"uuid": node["uuid"], "name": node["name"],
                 "labels": list(node.get("labels") or []),
                 "mentions": int(node.get("mentions", 0)),
                 "created_at": _iso(node.get("created_at")),
                 "attributes": dict(node.get("attributes") or {})}
                for node in nodes]

    def get_edges(self, session_id: str) -> List[Dict[str, Any]]:
        session = self._session(self._load(), session_id)
        names = {node["uuid"]: node["name"] for node in session["nodes"].values()}
        edges = sorted(session.get("edges") or [],
                       key=lambda edge: (-float(edge.get("weight", 1.0)),
                                         edge["uuid"]))
        return [{"uuid": edge["uuid"],
                 "source": names.get(edge["source"], edge["source"]),
                 "target": names.get(edge["target"], edge["target"]),
                 "relation": edge["relation"], "name": edge.get("name"),
                 "weight": float(edge.get("weight", 1.0)),
                 "created_at": _iso(edge.get("created_at"))} for edge in edges]

    def graph(self, session_id: str) -> Dict[str, Any]:
        return {"nodes": self.get_nodes(session_id),
                "edges": self.get_edges(session_id)}
    # ---- search --------------------------------------------------------
    def _vectors(self, session: Dict[str, Any], scope: str) -> List[Tuple[str, str, Dict[str, Any]]]:
        """(uuid, text, payload) triples for one scope."""
        rows: List[Tuple[str, str, Dict[str, Any]]] = []
        if scope == MESSAGES:
            for message in session["messages"]:
                rows.append((message["uuid"], message["content"], message))
        elif scope == FACTS:
            for fact in session["facts"].values():
                if fact.get("invalid_at"):
                    continue
                rows.append((fact["uuid"], fact["fact"], fact))
        elif scope == SUMMARY:
            content = session["summary"].get("content") or ""
            if content:
                rows.append(("summary", content, session["summary"]))
        else:
            raise ZepError("unknown search_scope %r "
                           "(messages | summary | facts)" % (scope,))
        return rows

    def search(self, session_id: str, query: str, limit: int = 5,
               search_scope: Any = MESSAGES, search_type: str = SIMILARITY,
               mmr_lambda: float = 0.5, include_facts: bool = False
               ) -> Dict[str, Any]:
        text_query = str(query or "").strip()
        if not text_query:
            raise ZepError("search query is required")
        session = self._session(self._load(), session_id)
        scopes = ([str(item) for item in search_scope]
                  if isinstance(search_scope, (list, tuple)) else [str(search_scope)])
        query_vec = self._embed(text_query)
        lexical = {}
        results: Dict[str, Any] = {"query": text_query, "scope": scopes,
                                   "search_type": search_type, "hits": []}
        hits: List[Dict[str, Any]] = []
        for scope in scopes:
            rows = self._vectors(session, scope)
            if not rows:
                continue
            lexical = bm25(text_query, [(uuid_, text) for uuid_, text, _ in rows])
            scored: List[Tuple[str, List[float], float]] = []
            for uuid_, text, _payload in rows:
                vector = self._embed(text)
                relevance = 0.75 * cosine(query_vec, vector) + 0.25 * lexical.get(uuid_, 0.0)
                scored.append((uuid_, vector, relevance))
            if str(search_type).casefold() == MMR:
                picked = mmr_select(scored, int(limit), float(mmr_lambda))
            else:
                picked = [(uuid_, round(score, 6)) for uuid_, _vec, score in
                          sorted(scored, key=lambda item: (-item[2], item[0]))[:max(0, int(limit))]]
            by_uuid = {uuid_: payload for uuid_, _text, payload in rows}
            for uuid_, score in picked:
                payload = by_uuid[uuid_]
                if scope == MESSAGES:
                    hit = self._public_message(payload)
                    hit["score"] = score
                    hit["kind"] = "message"
                elif scope == FACTS:
                    hit = self._public_fact(payload)
                    hit["score"] = score
                    hit["kind"] = "fact"
                else:
                    hit = {"kind": "summary", "uuid": "summary",
                           "content": payload.get("content", ""),
                           "message_count": payload.get("message_count", 0),
                           "score": score}
                hits.append(hit)
        hits.sort(key=lambda hit: -float(hit.get("score", 0.0)))
        results["hits"] = hits[:max(0, int(limit))]
        if include_facts:
            results["facts"] = self.get_facts(session_id, valid_only=True, limit=10)
        _audit("search", session=session_id, scope=",".join(scopes),
               query=text_query, hits=len(results["hits"]))
        return results

    # ---- summary + context ---------------------------------------------
    def build_summary(self, session_id: str, max_sentences: int = 6) -> Dict[str, Any]:
        """Deterministic extractive summary of the session so far."""
        with self._lock:
            state = self._load()
            session = self._session(state, session_id)
            if not session["messages"]:
                return {"session_id": session_id, "content": "",
                        "message_count": 0, "updated_at": None,
                        "facts_used": 0}
            key_terms = set()
            for message in session["messages"]:
                for token in tokens(message["content"]):
                    if token not in _STOPWORDS and len(token) > 3:
                        key_terms.add(token)
            scored: List[Tuple[float, int, str]] = []
            for index, sentence in enumerate(
                    part for message in session["messages"]
                    for part in sentences(message["content"])):
                words = [word for word in tokens(sentence) if word not in _STOPWORDS]
                if not words:
                    continue
                weight = sum(1.0 for word in words if word in key_terms) / (len(words) ** 0.5)
                scored.append((weight, index, sentence))
            chosen: List[Tuple[int, str]] = []
            used = set()
            for _weight, index, sentence in sorted(scored, key=lambda item: (-item[0], item[1])):
                if sentence in used:
                    continue
                used.add(sentence)
                chosen.append((index, sentence))
                if len(chosen) >= max(1, int(max_sentences)):
                    break
            body = " ".join(sentence for _index, sentence in sorted(chosen))
            summarizer = getattr(self, "summarizer", None)
            if summarizer is not None:
                try:
                    llm_body = summarizer(session["messages"])
                except Exception:
                    llm_body = None
                if llm_body:
                    body = str(llm_body).strip()
            facts = [fact for fact in session["facts"].values()
                     if not fact.get("invalid_at")]
            if facts and "Facts:" not in body:
                body += " Facts: " + "; ".join(fact["fact"] for fact in facts[:5]) + "."
            session["summary"] = {"content": body[:4000],
                                  "message_count": len(session["messages"]),
                                  "updated_at": _now()}
            session["updated_at"] = _now()
            self._save(state)
        _audit("summary", session=session_id, messages=len(session["messages"]))
        return {"session_id": session_id, "content": body[:4000],
                "message_count": len(session["messages"]),
                "updated_at": _iso(session["summary"]["updated_at"]),
                "facts_used": len(facts)}

    def summary(self, session_id: str) -> Dict[str, Any]:
        session = self._session(self._load(), session_id)
        summary = session.get("summary") or {}
        if (not summary.get("content")
                or int(summary.get("message_count", 0)) != len(session["messages"])):
            return self.build_summary(session_id)
        return {"session_id": session_id, "content": summary.get("content", ""),
                "message_count": summary.get("message_count", 0),
                "updated_at": _iso(summary.get("updated_at")),
                "facts_used": len([fact for fact in session["facts"].values()
                                   if not fact.get("invalid_at")])}

    def build_context(self, session_id: str, max_messages: int = 6) -> str:
        """The context block Zep returns with ``return_context=True``."""
        session = self._session(self._load(), session_id)
        parts: List[str] = []
        facts = [fact for fact in session["facts"].values()
                 if not fact.get("invalid_at")]
        if facts:
            parts.append("FACTS:\n" + "\n".join(
                "- " + fact["fact"] for fact in
                sorted(facts, key=lambda item: item.get("valid_at") or 0)[:10]))
        nodes = self.get_nodes(session_id)[:8]
        if nodes:
            parts.append("ENTITIES: " + ", ".join(node["name"] for node in nodes))
        if session["messages"]:
            recent = session["messages"][-max(1, int(max_messages)):]
            parts.append("RECENT:\n" + "\n".join(
                "%s: %s" % (message.get("name", message["role"]), message["content"])
                for message in recent))
        return "\n\n".join(parts) if parts else ""


# --------------------------------------------------------------------------
# stats / check view
# --------------------------------------------------------------------------

_DEFAULT_MEMORY: Optional[Memory] = None


def get_memory(path: Any = None) -> Memory:
    global _DEFAULT_MEMORY
    if path is not None:
        return Memory(path=path)
    if _DEFAULT_MEMORY is None:
        _DEFAULT_MEMORY = Memory()
    return _DEFAULT_MEMORY


def reset_memory() -> None:
    global _DEFAULT_MEMORY
    _DEFAULT_MEMORY = None


def stats() -> Dict[str, Any]:
    memory = get_memory()
    state = memory._load()
    sessions = state["sessions"]
    facts = sum(len(session["facts"]) for session in sessions.values())
    valid = sum(len([fact for fact in session["facts"].values()
                     if not fact.get("invalid_at")])
                for session in sessions.values())
    messages = sum(len(session["messages"]) for session in sessions.values())
    path = memory.path
    return {
        "version": VERSION,
        "license": LICENSE,
        "memory": str(path),
        "sessions": len(sessions),
        "messages": messages,
        "facts": facts,
        "valid_facts": valid,
        "invalidated_facts": facts - valid,
        "nodes": sum(len(session["nodes"]) for session in sessions.values()),
        "edges": sum(len(session.get("edges") or [])
                     for session in sessions.values()),
        "state_bytes": path.stat().st_size if path.exists() else 0,
        "audit": verify_audit(),
    }


def stats_text() -> str:
    return json.dumps(stats(), indent=2, ensure_ascii=False)


def check_view() -> str:
    st = stats()
    return "\n".join([
        "🧠 ZEP NATIVE %s [%s]" % (st["version"], LICENSE),
        "   sessions=%d messages=%d facts=%d (valid %d, invalidated %d)"
        % (st["sessions"], st["messages"], st["facts"], st["valid_facts"],
           st["invalidated_facts"]),
        "   nodes=%d edges=%d state=%.1f KB audit=%s"
        % (st["nodes"], st["edges"], st["state_bytes"] / 1024.0,
           "ok" if st["audit"]["ok"] else "BROKEN"),
        "   commands: zep_native check | sessions | new <session> [user] |"
        " say <session> <text> | get <session> [n] | facts <session> |"
        " graph <session> | timeline <session> | summary <session> |"
        " search <session> <query> | demo | bench [n] | audit | verify | reset",
    ])


# --------------------------------------------------------------------------
# demo / bench
# --------------------------------------------------------------------------

DEMO_MESSAGES = [
    {"role": "user", "content": "I work at OKTIMAS as an AI engineer."},
    {"role": "user", "content": "I live in Karachi. I love cricket."},
    {"role": "assistant", "content": "Noted, Hassan. I will remember that."},
    {"role": "user", "content": "My laptop is a Dell XPS 15."},
    {"role": "user", "content": "Actually I live in Lahore now."},
]


def demo() -> str:
    import shutil
    import tempfile

    root = Path(tempfile.mkdtemp(prefix="zep_native_demo_"))
    checks: List[Tuple[str, bool]] = []
    try:
        memory = Memory(path=root / "state.json")
        memory.add_session("chat-1", user_id="hassan")
        added = memory.add("chat-1", DEMO_MESSAGES[:1])
        checks.append(("add message", len(added["messages"]) == 1))
        checks.append(("fact extracted", any("OKTIMAS" in fact["fact"]
                                             for fact in added["facts"])))
        memory.add("chat-1", DEMO_MESSAGES[1:2])
        checks.append(("second fact", len(memory.get_facts("chat-1")) >= 2))
        ids = [message["id"] for message in memory.get("chat-1")]
        checks.append(("message ids", ids == [1, 2]))
        checks.append(("lastn", len(memory.get("chat-1", lastn=1)) == 1))
        memory.add("chat-1", DEMO_MESSAGES[2:4])
        facts_before = memory.get_facts("chat-1")
        memory.add("chat-1", DEMO_MESSAGES[4:5])
        facts_after = memory.get_facts("chat-1")
        invalidated = [fact for fact in memory.get_facts("chat-1", valid_only=False)
                       if not fact["valid"]]
        checks.append(("contradiction invalidates",
                       any("Karachi" in fact["object"] for fact in invalidated)))
        checks.append(("new fact valid",
                       any("Lahore" in fact["object"] for fact in facts_after)))
        checks.append(("valid_only hides old",
                       not any("Karachi" in fact["object"] for fact in facts_after)))
        checks.append(("history kept", len(memory.get_facts("chat-1", valid_only=False))
                       > len(facts_after)))
        checks.append(("mentions counted",
                       all(fact["mentions"] >= 1 for fact in facts_after)))
        checks.append(("fact timeline dates",
                       all(fact["valid_at"] for fact in facts_after)))
        dup = memory.add_fact("chat-1", subject="hassan", predicate="likes",
                              object="cricket")
        checks.append(("manual fact",
                       dup["fact"].casefold().startswith("hassan")))
        checks.append(("dedupe bumps mentions",
                       any(fact["mentions"] > 1 for fact in memory.get_facts("chat-1"))))
        target = memory.add_fact("chat-1", subject="Hassan", predicate="uses",
                                 object="Vim")
        memory.invalidate_fact("chat-1", target["uuid"])
        checks.append(("invalidate_fact",
                       not [fact for fact in memory.get_facts("chat-1")
                            if fact["uuid"] == target["uuid"]]))
        checks.append(("graph nodes", len(memory.get_nodes("chat-1")) >= 3))
        checks.append(("graph edges", len(memory.get_edges("chat-1")) >= 2))
        checks.append(("edge weights", all(edge["weight"] >= 1.0
                                           for edge in memory.get_edges("chat-1"))))
        hits = memory.search("chat-1", "where does Hassan live", limit=3)
        checks.append(("search messages", bool(hits["hits"])))
        fact_hits = memory.search("chat-1", "laptop", limit=3, search_scope=FACTS)
        checks.append(("search facts", all(hit["kind"] == "fact"
                                           for hit in fact_hits["hits"])))
        mmr_hits = memory.search("chat-1", "hassan work laptop", limit=2,
                                 search_type=MMR, mmr_lambda=0.7)
        checks.append(("mmr search", len(mmr_hits["hits"]) == 2))
        multi = memory.search("chat-1", "laptop", limit=4,
                              search_scope=[MESSAGES, FACTS])
        kinds = {hit["kind"] for hit in multi["hits"]}
        checks.append(("multi scope", "message" in kinds or "fact" in kinds))
        summary = memory.summary("chat-1")
        checks.append(("summary content", bool(summary["content"])
                       and summary["message_count"] == 5))
        checks.append(("summary cached", memory.summary("chat-1")["content"]
                       == summary["content"]))
        context = memory.build_context("chat-1")
        checks.append(("context has facts", context.startswith("FACTS:")))
        events = memory.timeline("chat-1")
        checks.append(("timeline ordered",
                       [event["at"] for event in events] ==
                       sorted(event["at"] for event in events)))
        checks.append(("timeline has invalid",
                       any(event["kind"] == "fact_invalid" for event in events)))
        before = memory.get_session("chat-1")["message_count"]
        memory.add_session("chat-2", user_id="ali")
        memory.add("chat-2", [{"role": "user",
                               "content": "Ali works at Netsol."}])
        checks.append(("session isolation",
                       memory.get_session("chat-2")["message_count"] == 1
                       and memory.get_session("chat-1")["message_count"] == before))
        reloaded = Memory(path=root / "state.json")
        checks.append(("persistence", reloaded.get_session("chat-1")
                       ["message_count"] == before))
        checks.append(("persisted facts", len(reloaded.get_facts("chat-1"))
                       == len(memory.get_facts("chat-1"))))
        checks.append(("audit chain", verify_audit()["ok"]))
        checks.append(("delete session", memory.delete_session("chat-2")
                       and len(memory.list_sessions()) == 1))
        checks.append(("missing session raises", _raises(memory.get_session,
                                                         "ghost")))
        passed = sum(1 for _, ok in checks if ok)
        lines = ["🧪 ZEP NATIVE DEMO — %d/%d checks" % (passed, len(checks))]
        for label, ok in checks:
            lines.append("   %s %s" % ("✅" if ok else "❌", label))
        return "\n".join(lines)
    except Exception as exc:
        return "❌ demo error: %s: %s" % (type(exc).__name__, exc)
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _raises(func, *args) -> bool:
    try:
        func(*args)
    except Exception:
        return True
    return False


def bench(n: int = 200, queries: int = 10) -> Dict[str, Any]:
    import random
    import shutil
    import tempfile

    n = max(5, min(int(n), 2000))
    queries = max(1, min(int(queries), 100))
    rng = random.Random(7)
    cities = ["karachi", "lahore", "islamabad", "quetta", "multan"]
    tools = ["vim", "python", "excel", "docker", "photoshop"]
    root = Path(tempfile.mkdtemp(prefix="zep_native_bench_"))
    try:
        memory = Memory(path=root / "state.json")
        memory.add_session("bench", user_id="hassan")
        start = time.perf_counter()
        batch = []
        for index in range(n):
            batch.append({"role": "user",
                          "content": "Person%d lives in %s and uses %s." % (
                              index, cities[index % len(cities)],
                              tools[index % len(tools)])})
        memory.add("bench", batch)
        out = {"messages": n, "queries": queries}
        out["add_ms_total"] = round((time.perf_counter() - start) * 1000, 1)
        out["add_ms_per_message"] = round(out["add_ms_total"] / n, 3)
        out["facts"] = len(memory.get_facts("bench"))
        start = time.perf_counter()
        for index in range(queries):
            memory.search("bench", "who lives in %s" % cities[index % len(cities)],
                          limit=5)
        out["search_ms"] = round((time.perf_counter() - start) * 1000 / queries, 2)
        start = time.perf_counter()
        for index in range(queries):
            memory.search("bench", "uses %s" % tools[index % len(tools)],
                          limit=5, search_scope=FACTS)
        out["fact_search_ms"] = round(
            (time.perf_counter() - start) * 1000 / queries, 2)
        start = time.perf_counter()
        memory.get_facts("bench")
        out["facts_ms"] = round((time.perf_counter() - start) * 1000, 2)
        start = time.perf_counter()
        memory.build_summary("bench")
        out["summary_ms"] = round((time.perf_counter() - start) * 1000, 2)
        out["state_mb"] = round((root / "state.json").stat().st_size / 2 ** 20, 2)
        return out
    finally:
        shutil.rmtree(root, ignore_errors=True)


# --------------------------------------------------------------------------
# registry tool
# --------------------------------------------------------------------------


def _json_or(value: Any, default: Any) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (list, dict)):
        return value
    try:
        return json.loads(value)
    except Exception:
        return default


def tool_zep_native(op: str = "check", session: str = "", user_id: str = "",
                    text: str = "", messages: Any = None, query: str = "",
                    limit: int = 5, scope: str = MESSAGES,
                    search_type: str = SIMILARITY, mmr_lambda: float = 0.5,
                    lastn: int = 0, fact_uuid: str = "", subject: str = "",
                    predicate: str = "is", object: str = "", n: int = 200,
                    **kw: Any) -> str:
    """Registry tool ``zep_native`` — always returns text, never raises."""
    action = str(op or "check").strip().casefold()
    try:
        memory = get_memory()
        if action in ("check", "status", "help"):
            return check_view()
        if action == "stats":
            return stats_text()
        if action == "sessions":
            return json.dumps(memory.list_sessions(), indent=2, ensure_ascii=False)[:12000]
        if action in ("new", "add_session", "create_session"):
            if not session:
                return "❌ zep_native new <session> [user_id]"
            info = memory.add_session(session, user_id=user_id)
            return "✅ session %s created (user=%s)" % (info["session_id"],
                                                       info["user_id"] or "-")
        if action in ("say", "add", "add_messages"):
            if not session:
                return "❌ zep_native say <session> <text>"
            payload = _json_or(messages, None)
            if payload is None:
                if not text:
                    return "❌ zep: message text is required"
                payload = [{"role": "user", "name": user_id or "user",
                            "content": text}]
            result = memory.add(session, payload)
            return json.dumps({"messages": len(result["messages"]),
                               "facts": [fact["fact"] for fact in result["facts"]],
                               "invalidated": [fact["fact"]
                                               for fact in result["invalidated"]]},
                              indent=2, ensure_ascii=False)
        if action in ("get", "messages"):
            return json.dumps(memory.get(session, lastn=int(lastn or 0) or None),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "facts":
            return json.dumps(memory.get_facts(session, valid_only=True,
                                               limit=int(limit) or None),
                              indent=2, ensure_ascii=False)[:12000]
        if action in ("facts_all", "history"):
            return json.dumps(memory.get_facts(session, valid_only=False,
                                               limit=int(limit) or None),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "search":
            if not query:
                return "❌ zep: query is required"
            scope_value: Any = scope
            if "," in str(scope):
                scope_value = [part.strip() for part in str(scope).split(",")
                               if part.strip()]
            return json.dumps(memory.search(session, query, limit=int(limit),
                                            search_scope=scope_value,
                                            search_type=search_type,
                                            mmr_lambda=float(mmr_lambda)),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "summary":
            return json.dumps(memory.summary(session), indent=2,
                              ensure_ascii=False)[:12000]
        if action == "context":
            return memory.build_context(session)
        if action in ("graph", "nodes"):
            return json.dumps(memory.graph(session), indent=2,
                              ensure_ascii=False)[:12000]
        if action == "edges":
            return json.dumps(memory.get_edges(session), indent=2,
                              ensure_ascii=False)[:12000]
        if action == "timeline":
            return json.dumps(memory.timeline(session), indent=2,
                              ensure_ascii=False)[:12000]
        if action in ("add_fact", "fact"):
            record = memory.add_fact(session, subject=subject, predicate=predicate,
                                     object=object, fact=text)
            return json.dumps(record, indent=2, ensure_ascii=False)[:6000]
        if action == "invalidate":
            if not fact_uuid:
                return "❌ zep: fact_uuid is required"
            return json.dumps(memory.invalidate_fact(session, fact_uuid),
                              indent=2, ensure_ascii=False)[:6000]
        if action in ("delete", "delete_session"):
            if not session:
                return "❌ zep_native delete <session>"
            return ("✅ session deleted" if memory.delete_session(session)
                    else "❌ session not found")
        if action == "demo":
            return demo()
        if action == "bench":
            return json.dumps(bench(int(n or 200)), indent=2, ensure_ascii=False)
        if action in ("audit", "audit_tail"):
            return json.dumps(audit_tail(max(1, min(int(n or 10), 30))),
                              indent=2, ensure_ascii=False)[:12000]
        if action == "verify":
            return json.dumps(verify_audit(), ensure_ascii=False)
        if action == "reset":
            memory.reset()
            return "✅ zep reset"
        return ("❌ zep_native ops: check | stats | sessions | new | say | get |"
                " facts | facts_all | search | summary | context | graph | edges"
                " | timeline | add_fact | invalidate | delete | demo | bench |"
                " audit | verify | reset")
    except ZepError as exc:
        return "❌ zep: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ zep error: %s: %s" % (type(exc).__name__, exc)


# --------------------------------------------------------------------------
# router
# --------------------------------------------------------------------------


def handle_zep_native_command(text: str = "", raw: str = "") -> Optional[str]:
    """Master-brain route for ``zepnative | zep_native | zep_layer | zepn``."""
    line = str(text or "").strip()
    if not line:
        return None
    parts = line.split(maxsplit=2)
    head = parts[0].casefold()
    if head not in ("zepnative", "zep_native", "zep_layer", "zepn"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else "check"
    rest = parts[2] if len(parts) > 2 else ""
    try:
        memory = get_memory()
        if sub in ("check", "status", "help"):
            return check_view()
        if sub == "stats":
            return stats_text()
        if sub == "sessions":
            rows = memory.list_sessions()
            if not rows:
                return "🗂️ no zep sessions yet — zep_native new <session>"
            return "\n".join("🗂️ %s (user=%s, messages=%d, facts=%d)" % (
                row["session_id"], row["user_id"] or "-",
                row["message_count"], row["fact_count"]) for row in rows)
        if sub in ("new", "create"):
            bits = rest.split()
            if not bits:
                return "❌ zep_native new <session> [user_id]"
            info = memory.add_session(bits[0], user_id=bits[1] if len(bits) > 1 else "")
            return "✅ session %s (user=%s)" % (info["session_id"],
                                               info["user_id"] or "-")
        if sub in ("say", "add"):
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ zep_native say <session> <text>"
            result = memory.add(bits[0], [{"role": "user", "content": bits[1]}])
            facts = [fact["fact"] for fact in result["facts"]]
            old = [fact["fact"] for fact in result["invalidated"]]
            out = ["✅ %d message(s) stored" % len(result["messages"])]
            if facts:
                out.append("   facts: " + " | ".join(facts))
            if old:
                out.append("   invalidated: " + " | ".join(old))
            return "\n".join(out)
        if sub == "get":
            bits = rest.split()
            if not bits:
                return "❌ zep_native get <session> [n]"
            lastn = int(bits[1]) if len(bits) > 1 and bits[1].isdigit() else 0
            rows = memory.get(bits[0], lastn=lastn or None)
            if not rows:
                return "📭 no messages"
            return "\n".join("%s: %s" % (row["name"], row["content"])
                             for row in rows)
        if sub == "facts":
            if not rest.strip():
                return "❌ zep_native facts <session>"
            facts = memory.get_facts(rest.strip())
            if not facts:
                return "📭 no valid facts"
            return "\n".join("• %s%s" % (fact["fact"],
                                         " (x%d)" % fact["mentions"]
                                         if fact["mentions"] > 1 else "")
                             for fact in facts)
        if sub == "graph":
            if not rest.strip():
                return "❌ zep_native graph <session>"
            graph = memory.graph(rest.strip())
            lines = ["🕸️ nodes: " + ", ".join(node["name"] for node in graph["nodes"])]
            lines.extend("   %s -%s-> %s" % (edge["source"], edge["relation"],
                                             edge["target"])
                         for edge in graph["edges"][:20])
            return "\n".join(lines)
        if sub == "timeline":
            if not rest.strip():
                return "❌ zep_native timeline <session>"
            events = memory.timeline(rest.strip())
            return "\n".join("%s [%s] %s" % (event["at"], event["kind"],
                                             event["text"][:80])
                             for event in events[-20:])
        if sub == "summary":
            if not rest.strip():
                return "❌ zep_native summary <session>"
            info = memory.summary(rest.strip())
            return "📝 %s\n   (%d messages)" % (info["content"],
                                                info["message_count"])
        if sub == "search":
            bits = rest.split(maxsplit=1)
            if len(bits) < 2:
                return "❌ zep_native search <session> <query>"
            found = memory.search(bits[0], bits[1], limit=5)
            if not found["hits"]:
                return "🔍 no match"
            return "\n".join("🔍 %.3f  %s" % (hit["score"],
                                              str(hit.get("content") or hit.get("fact"))[:100])
                             for hit in found["hits"])
        if sub == "demo":
            return demo()
        if sub == "bench":
            n = int(rest.strip()) if rest.strip().isdigit() else 200
            return json.dumps(bench(n), indent=2, ensure_ascii=False)
        if sub == "audit":
            return json.dumps(audit_tail(10), indent=2, ensure_ascii=False)[:6000]
        if sub == "verify":
            return json.dumps(verify_audit(), ensure_ascii=False)
        if sub == "reset":
            memory.reset()
            return "✅ zep reset"
        return ("❌ zep_native commands: check | stats | sessions | new | say |"
                " get | facts | graph | timeline | summary | search | demo |"
                " bench | audit | verify | reset")
    except ZepError as exc:
        return "❌ zep: %s" % exc
    except Exception as exc:  # pragma: no cover - defensive
        return "❌ zep error: %s: %s" % (type(exc).__name__, exc)


def zep_native_get_info() -> Dict[str, Any]:
    try:
        st = stats()
    except Exception:
        st = {"sessions": 0}
    return {
        "name": "Zep (native)",
        "repo": SOURCE,
        "license": LICENSE,
        "available": True,
        "version": VERSION,
        "sessions": st.get("sessions", 0),
        "tools": ["zep_native"],
        "routes": ["zepnative", "zep_native", "zep_layer", "zepn"],
    }


__all__ = [
    "VERSION", "LICENSE", "SOURCE", "ZepError", "SessionNotFoundError",
    "FactNotFoundError", "Memory", "extract_facts", "embed", "cosine", "bm25",
    "mmr_select", "MESSAGES", "SUMMARY", "FACTS", "SIMILARITY", "MMR",
    "get_memory", "reset_memory", "stats", "stats_text", "check_view",
    "tool_zep_native", "handle_zep_native_command", "zep_native_get_info",
    "demo", "bench", "audit_tail", "verify_audit",
]
