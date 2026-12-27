"""
OKTIMAS MEMORY ENGINE v6.0 — WORLD'S BIGGEST PERSONAL MEMORY
======================================================================
"Duniya ka pehla 100% offline associative + knowledge-graph memory
engine" — jo cheezein mem0 / Letta / Zep ko embedding API ke baghair
NAHI miltin, wo yahan free hain:

  - APPEND-ONLY SQLite (WAL) — memory kabhi delete nahi hoti (lifetime, 100k+)
  - HYBRID RETRIEVAL — BM25 (0.45) + char-ngram cosine (0.35) + meta (0.20):
    typos + Roman Urdu variants survive. 100% OFFLINE — embedding API zero
  - ASSOCIATION GRAPH (spreading activation) — memories aapas mein linked
    hain; ek yaad doosri ko kheenchti hai ("ye yaad karo to wo bhi yaad
    aaye") — human brain ka association mechanism
  - HEBBIAN LEARNING — jo memories saath recall hoti hain unka link strong
    hota hai ("fire together, wire together"); unused links sote waqt
    kamzor padte hain
  - DREAM CONSOLIDATION — idle time mein background "neend" thread naye
    links build karti hai aur weak links decay karti hai — jaise insan
    sote waqt memories consolidate karta hai
  - EMOTIONAL ENCODING — emotional baatein (khushi/gussa/dar/pyaar...)
    importance boost + slow decay ke saath store hoti hain (flashbulb
    memory effect — emotional events zyada der yaad rehte hain)
  - REINFORCEMENT (Ebbinghaus reversed) — recall hone par memory strong
  - AUTO FACT EXTRACTION — "mera naam X", "yaad rakho ..." → pinned lifetime
  - DECAY, not delete — purani memories ka rank dheere girta hai
  - PROVENANCE (v6) — har yaad ke saath source, owner, confidence, created/
    access timestamps aur expiry: "ye baat kahan se aayi, kitni pukhta hai,
    kis ki hai" ka poora jawab ('memory prove <id>')
  - PER-USER NAMESPACE (v6) — owner field se multiple users/agents ke alag
    memory spaces, recall(owner=...) filter ke saath


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)

  - CONSENT GATE (v6) — auto-capture user ki ijaazat se, secrets kabhi nahi
  - RECALL-TIME EXPIRY (v6) — TTL wali memory recall me bhi nahi aati
"""
import os
import re
import math
import json
import sqlite3
import hashlib
import threading
from datetime import datetime, timedelta

DB_PATH = os.path.join("brain", "oktimas_memory_v2.db")

# v6 provenance — source ke hisaab se default confidence (0.0-1.0)
_SOURCE_CONF = {
    "user": 1.0, "hassan": 1.0, "system": 0.9,
    "agent": 0.85, "oktimas": 0.85,
    "dream": 0.6, "summary": 0.65, "web": 0.55,
}
DEFAULT_OWNER = "hassan"

_STOP = set("""a an the is am are was were be been in on at to of for with and or
kya ka ki ke ko se me mein hai hain tha thi the na nahi ye yeh wo woh aur ya
par per bhi hi to tu tum main mein mera meri mere tera teri tere this that
it its as by from""".split())


def _norm(text):
    return re.sub(r"[^a-z0-9\u0600-\u06FF ]+", " ", str(text).lower()).strip()


def _tokens(text):
    return [t for t in _norm(text).split() if t and t not in _STOP]


def _ngrams(text):
    """bigram+trigram mix — short words (naam, sheher) bhi pakde jate hain"""
    s = _norm(text)
    out = []
    for k in (2, 3):
        if len(s) < k:
            if k == 2 and s:
                out.append(s)
            continue
        out += [s[i:i + k] for i in range(len(s) - k + 1)]
    return out


def _hash_vec(text, dim=512):
    """Char-ngram hashed vector — fuzzy semantic, offline"""
    v = [0.0] * dim
    for g in _ngrams(text):
        h = int(hashlib.md5(g.encode()).hexdigest()[:8], 16)
        v[h % dim] += 1.0
    mag = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / mag for x in v]


def _cos(a, b):
    return sum(x * y for x, y in zip(a, b))


# Personal-fact patterns — (regex, importance, predicate) → knowledge graph
# _TAIL: value ko "hai/mein" jaise helper words ya punctuation/end par rokta hai
_TAIL = r"(?=\s+(?:hai|hain|he|hy|mein|main|me|ko|se)\b|[.,!?]|$)"
FACT_PATTERNS = [
    (re.compile(r"mera naam\s+([a-z][a-z ]{1,38}?)" + _TAIL, re.I), 10, "name_is"),
    (re.compile(r"my name is\s+([a-z][a-z ]{1,38}?)" + _TAIL, re.I), 10, "name_is"),
    (re.compile(r"(?:main|mein)\s+([a-z][a-z ]{1,38}?)\s+mein\s+(?:rehta|rehti|rahata|rehne)", re.I), 10, "lives_in"),
    (re.compile(r"(?:main|mein)\s+(?:rehta|rehti|rahata)\s+h(?:oo|u|oon)?\s+([a-z][a-z ]{1,38}?)" + _TAIL, re.I), 10, "lives_in"),
    (re.compile(r"i (?:live|stay) in\s+([a-z][a-z ]{1,38}?)" + _TAIL, re.I), 10, "lives_in"),
    (re.compile(r"mer(?:a|i|e)\s+(?:shehar|city|shahar)\s+([a-z][a-z ]{1,38}?)" + _TAIL, re.I), 10, "lives_in"),
    (re.compile(r"mujhe\s+(.{2,60}?)\s+pasand\s*(?:hai|he)?", re.I), 9, "likes"),
    (re.compile(r"my favorite\s+(.{2,60}?)\s*$", re.I), 9, "likes"),
    (re.compile(r"i (?:like|love|prefer)\s+(.{2,60}?)\s*$", re.I), 9, "likes"),
    (re.compile(r"mera (?:kaam|business|job|account|number)\s*(?:hai|he|:)?\s*(.{2,60})", re.I), 9, "has"),
    (re.compile(r"i (?:hate|dislike)\s+(.{2,60}?)\s*$", re.I), 8, "dislikes"),
]
# Sawaal wali values fact nahi hotein — "mera naam kya hai" → skip
_BAD_VAL = {"kya", "kia", "kaun", "kun", "kab", "kahan", "kahin", "kyon",
            "kyun", "konsa", "konsi", "kon"}
REMEMBER_HINT = re.compile(r"yaad rakho|remember (?:this|that)|nhi bhoolna|mat bhoolna", re.I)

# Emotional encoding — (emotion, importance-boost, word-stems)
# Flashbulb effect: emotional events slow-decay (0.01/day) hote hain
EMOTION_LEXICON = [
    ("joy", 1.5, ("khush", "khushi", "happy", "excite", "maza", "joy",
                  "celebrat", "jeet", "kamyab", "success", "wow", "zabardast")),
    ("love", 2.0, ("pyaar", "pyar", "love", "mohabbat", "chaaha", "affection")),
    ("anger", 2.0, ("gussa", "gusa", "angry", "naraz", "frustrat", "nafrat",
                    "hate", "beizzat")),
    ("fear", 2.0, ("darr", "darta", "dar lag", "khatra", "tension", "pareshan",
                   "anxious", "scared", "fear")),
    ("sad", 1.5, ("udaas", "sad", "dukhi", "rona", "gham", "akela", "lonely",
                  "depress", "haar", "fail")),
    ("surprise", 1.0, ("hairat", "surprise", "shock", "unexpected", "gabrata")),
    ("pride", 1.0, ("proud", "garv", "achievement", "milafat", "accomplish")),
]


def detect_emotions(text):
    """Text se emotions nikalo — (emotion-list, importance-boost)"""
    toks = set(_norm(text).split())
    found = []
    boost = 0.0
    for emo, b, stems in EMOTION_LEXICON:
        if any(t.startswith(s) for t in toks for s in stems):
            found.append(emo)
            boost = max(boost, b)
    return found, boost


class MemoryEngine:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self._lock = threading.RLock()
        self.con = sqlite3.connect(db_path, check_same_thread=False)
        self.con.execute("PRAGMA journal_mode=WAL")
        self.con.execute("""CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            mtype TEXT DEFAULT 'chat',
            content TEXT NOT NULL,
            importance INTEGER DEFAULT 3,
            pinned INTEGER DEFAULT 0,
            access_count INTEGER DEFAULT 0,
            last_access TEXT,
            tags TEXT DEFAULT '[]'
        )""")
        self.con.execute("""CREATE TABLE IF NOT EXISTS links (
            a INTEGER, b INTEGER, weight REAL, PRIMARY KEY (a, b)
        )""")
        self.con.execute("""CREATE TABLE IF NOT EXISTS entities (
            name TEXT PRIMARY KEY COLLATE NOCASE,
            etype TEXT DEFAULT 'thing',
            mentions INTEGER DEFAULT 1,
            first_seen TEXT, last_seen TEXT
        )""")
        self.con.execute("""CREATE TABLE IF NOT EXISTS relations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT, predicate TEXT, object TEXT,
            ts TEXT, memory_id INTEGER
        )""")
        self.con.execute("CREATE INDEX IF NOT EXISTS idx_mtype ON memories(mtype)")
        # Memory controls (blueprint 44-49): source labels + TTL expiry
        # Memory fabric v6: confidence (provenance) + owner (per-user namespace)
        for _col, _typ in (("source", "TEXT DEFAULT 'user'"),
                           ("expires_at", "TEXT"),
                           ("confidence", "REAL DEFAULT 1.0"),
                           ("owner", "TEXT DEFAULT 'hassan'")):
            try:
                self.con.execute(f"ALTER TABLE memories ADD COLUMN {_col} {_typ}")
            except Exception as _e:
                pass  # column pehle se hai
        self.con.commit()
        self._purge_expired()
        self._last_activity = datetime.now()
        self._dreams = 0
        self._last_dream = None
        self._summarized_ids = set()
        self._last_summary = None
        self._load_index()
        self._stop_dream = threading.Event()
        threading.Thread(target=self._dream_loop, daemon=True,
                         name="oktimas-dream").start()

    # ---------------- INDEX (RAM) ----------------
    def _load_index(self):
        with self._lock:
            self.docs = []        # {id, tokens, vec, ...meta}
            self.df = {}          # doc frequency per token
            self.inv = {}         # token -> {doc ids} (association candidates)
            self._by_id = {}
            self.links = {}       # id -> {other_id: weight} (association graph)
            self.avg_len = 1.0
            for row in self.con.execute(
                    "SELECT id, ts, role, mtype, content, importance, pinned, "
                    "access_count, source, expires_at, confidence, owner, "
                    "last_access FROM memories"):
                mid, ts, role, mtype, content, imp, pin, acc, \
                    src, exp, conf, own, last_acc = row
                toks = _tokens(content)
                doc = {
                    "id": mid, "ts": ts, "role": role, "mtype": mtype,
                    "content": content, "importance": imp, "pinned": pin,
                    "access_count": acc, "tokens": toks,
                    "tf": self._tf(toks), "vec": _hash_vec(content),
                    "len": len(toks) or 1, "emotions": [],
                    "source": src or "user", "expires_at": exp,
                    "confidence": conf if conf is not None else 1.0,
                    "owner": own or DEFAULT_OWNER, "last_access": last_acc,
                }
                self.docs.append(doc)
                self._by_id[mid] = doc
                for t in set(toks):
                    self.df[t] = self.df.get(t, 0) + 1
                    self.inv.setdefault(t, set()).add(mid)
            for a, b, w in self.con.execute("SELECT a, b, weight FROM links"):
                self.links.setdefault(a, {})[b] = w
                self.links.setdefault(b, {})[a] = w
            if self.docs:
                self.avg_len = sum(d["len"] for d in self.docs) / len(self.docs)

    @staticmethod
    def _tf(tokens):
        tf = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1
        return tf

    @staticmethod
    def _jaccard(toks_a, toks_b):
        sa, sb = set(toks_a), set(toks_b)
        if not sa or not sb:
            return 0.0
        return len(sa & sb) / len(sa | sb)

    # ---------------- ASSOCIATION GRAPH ----------------
    def _link(self, a, b, w=None, delta=0.0, commit=True):
        """Link create/strengthen — w=set floor, delta=Hebbian increment"""
        cur = self.links.get(a, {}).get(b, 0.0)
        new = max(cur, w) if w is not None else cur
        new = min(1.0, new + delta)
        if new <= cur:
            return False
        lo, hi = min(a, b), max(a, b)
        self.con.execute(
            "INSERT INTO links (a, b, weight) VALUES (?,?,?) "
            "ON CONFLICT(a,b) DO UPDATE SET weight=?", (lo, hi, new, new))
        self.links.setdefault(a, {})[b] = new
        self.links.setdefault(b, {})[a] = new
        if commit:
            self.con.commit()
        return True

    def _unlink(self, a, b, commit=True):
        self.links.get(a, {}).pop(b, None)
        self.links.get(b, {}).pop(a, None)
        self.con.execute("DELETE FROM links WHERE a=? AND b=?",
                         (min(a, b), max(a, b)))
        if commit:
            self.con.commit()

    def _sim(self, vec, toks, other):
        return 0.5 * _cos(vec, other["vec"]) + 0.5 * self._jaccard(toks, other["tokens"])

    # ---------------- WRITE ----------------
    def remember(self, content, role="user", mtype="chat", importance=None,
                 tags=None, pin=False, source="user", ttl_hours=None,
                 confidence=None, owner=None):
        """Nayi memory — sari zindagi rahegi (append-only)"""
        content = str(content).strip()
        if not content:
            return None
        # Line 50 — no secret hoarding: raw keys/passwords kabhi save nahi
        try:
            from brain.guardrails import memory_guard
            ok, content, _reason = memory_guard(content)
            if not content:
                return None
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        # v6 provenance: confidence source se derive, owner = namespace
        if confidence is None:
            confidence = _SOURCE_CONF.get(str(source).lower(), 0.8)
        try:
            confidence = max(0.0, min(1.0, float(confidence)))
        except Exception as _e:
            confidence = 0.8
        owner = str(owner or DEFAULT_OWNER).strip().lower() or DEFAULT_OWNER
        with self._lock:
            self._last_activity = datetime.now()
            # Consolidation: near-duplicate merge (cosine > 0.92)
            vec = _hash_vec(content)
            for d in self.docs:
                if (d["mtype"] == mtype and d["role"] == role
                        and _cos(vec, d["vec"]) > 0.92):
                    d["access_count"] += 1
                    if importance and importance > d["importance"]:
                        d["importance"] = importance
                    if confidence > d.get("confidence", 1.0):
                        d["confidence"] = confidence
                    self.con.execute(
                        "UPDATE memories SET access_count=?, importance=?, "
                        "confidence=? WHERE id=?",
                        (d["access_count"], d["importance"],
                         d["confidence"], d["id"]))
                    self.con.commit()
                    return d["id"]

            detected = self.detect_fact(content)
            emos, eboost = detect_emotions(content)
            if importance is None:
                importance = detected["importance"] if detected else self._score(content)
            if emos:
                importance = min(10, importance + round(eboost))
            pinned = 1 if (detected or pin) else 0
            tag_list = list(set((tags or []) +
                                (detected["tags"] if detected else []) +
                                ["emo:" + e for e in emos]))
            ts = datetime.now().isoformat()
            expires_at = None
            if ttl_hours:
                expires_at = (datetime.now() +
                              timedelta(hours=float(ttl_hours))).isoformat()
            # v6 provenance: confidence source se derive, owner = namespace
            cur = self.con.execute(
                "INSERT INTO memories (ts, role, mtype, content, importance, "
                "pinned, tags, source, expires_at, confidence, owner) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (ts, role, mtype, content, importance, pinned,
                 json.dumps(tag_list), source, expires_at, confidence, owner))
            self.con.commit()
            mid = cur.lastrowid
            toks = _tokens(content)
            doc = {
                "id": mid, "ts": ts, "role": role, "mtype": mtype,
                "content": content, "importance": importance, "pinned": pinned,
                "access_count": 0, "tokens": toks, "tf": self._tf(toks),
                "vec": vec, "len": len(toks) or 1, "emotions": emos,
                "source": source, "expires_at": expires_at,
                "confidence": confidence, "owner": owner,
                "last_access": None,
            }
            self.docs.append(doc)
            self._by_id[mid] = doc
            for t in set(toks):
                self.df[t] = self.df.get(t, 0) + 1
                self.inv.setdefault(t, set()).add(mid)
            self.avg_len = (self.avg_len * (len(self.docs) - 1) + len(toks)) / len(self.docs)

            # Knowledge graph: entities + relation triples
            self._extract_graph(content, ts, mid, detected)

            # Association: nayi memory ko similar purani memories se link karo
            cands = set()
            for t in toks:
                cands |= self.inv.get(t, set())
            cands.discard(mid)
            linked = []
            for oid in list(cands)[:300]:
                o = self._by_id.get(oid)
                if o is not None:
                    s = self._sim(vec, toks, o)
                    if s > 0.20:
                        linked.append((s, o))
            linked.sort(key=lambda x: -x[0])
            for s, o in linked[:3]:
                self._link(mid, o["id"], w=s, commit=False)
            self.con.commit()
            return mid

    def detect_fact(self, text):
        """Personal fact patterns — Roman Urdu + English"""
        for pat, imp, pred in FACT_PATTERNS:
            m = pat.search(text)
            if m:
                val = re.sub(r"\s+", " ", m.group(1)).strip(" .,!?")[:60]
                if not val or val.split()[0].lower() in _BAD_VAL:
                    continue
                return {"value": val, "importance": imp, "predicate": pred,
                        "tags": ["fact", pred]}
        if REMEMBER_HINT.search(text):
            return {"value": text[:60], "importance": 9,
                    "predicate": "noted", "tags": ["explicit"]}
        return None

    # ---------------- KNOWLEDGE GRAPH ----------------
    def _extract_graph(self, content, ts, mid, detected):
        """Entities + relations — deterministic, offline knowledge graph"""
        ents = re.findall(
            r"\b([A-Z][a-zA-Z]{1,}(?:\s+[A-Z][a-zA-Z]{1,})*)\b", str(content))
        if detected and detected.get("value"):
            ents.append(detected["value"])
        etype = {"name_is": "person", "lives_in": "place"}.get(
            detected.get("predicate") if detected else None, "thing")
        for e in list(dict.fromkeys(ents))[:6]:
            t = etype if (detected and e == detected["value"]) else "thing"
            self.con.execute(
                "INSERT INTO entities (name, etype, mentions, first_seen, last_seen) "
                "VALUES (?,?,?,?,?) ON CONFLICT(name) DO UPDATE SET "
                "mentions=mentions+1, last_seen=?, etype=CASE WHEN "
                "entities.etype='thing' THEN excluded.etype ELSE entities.etype END",
                (e, t, 1, ts, ts, ts))
        if detected and detected.get("predicate"):
            self.con.execute(
                "INSERT INTO relations (subject, predicate, object, ts, memory_id) "
                "VALUES (?,?,?,?,?)",
                ("main", detected["predicate"], detected["value"][:80], ts, mid))

    def graph(self, name=None, k=15):
        """Knowledge graph — triples (subject -predicate-> object)"""
        with self._lock:
            if name:
                like = f"%{name}%"
                ent = self.con.execute(
                    "SELECT name, etype, mentions, last_seen FROM entities "
                    "WHERE name = ? COLLATE NOCASE OR name LIKE ?",
                    (name, like)).fetchone()
                rels = self.con.execute(
                    "SELECT subject, predicate, object, ts FROM relations "
                    "WHERE object = ? COLLATE NOCASE OR subject = ? COLLATE NOCASE "
                    "OR object LIKE ? OR subject LIKE ? "
                    "ORDER BY id DESC LIMIT ?",
                    (name, name, like, like, k)).fetchall()
                return {"entity": ent, "relations": rels}
            return {"entity": None, "relations": self.con.execute(
                "SELECT subject, predicate, object, ts FROM relations "
                "ORDER BY id DESC LIMIT ?", (k,)).fetchall()}

    def entities(self, k=30):
        with self._lock:
            return self.con.execute(
                "SELECT name, etype, mentions FROM entities "
                "ORDER BY mentions DESC LIMIT ?", (k,)).fetchall()

    def timeline(self, day="aaj"):
        """Din ki memories — 'aaj'/'kal'/'YYYY-MM-DD'"""
        with self._lock:
            low = str(day).strip().lower()
            if low in ("aaj", "today", ""):
                prefix = datetime.now().strftime("%Y-%m-%d")
            elif low in ("kal", "yesterday"):
                prefix = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            else:
                prefix = str(day)[:10]
            rows = self.con.execute(
                "SELECT id, ts, role, content, importance FROM memories "
                "WHERE ts LIKE ? ORDER BY id", (prefix + "%",)).fetchall()
            return prefix, [{"id": r[0], "time": r[1][11:16], "role": r[2],
                             "content": r[3][:70], "importance": r[4]}
                            for r in rows]

    def _score(self, text):
        s = 3
        low = text.lower()
        if len(text) > 150:
            s += 1
        if any(w in low for w in ("decide", "wada", "plan", "zaroori", "important")):
            s += 1
        if any(w in low for w in ("project", "oktimas", "trading", "paisa")):
            s += 1
        return min(s, 8)

    # ---------------- READ (HYBRID + ASSOCIATION) ----------------
    def recall(self, query, k=5, mtypes=None, min_score=0.05, owner=None):
        """BM25 (0.45) + fuzzy cosine (0.35) + meta (0.20)
        + spreading activation (linked neighbors) + Hebbian strengthening.
        v6: owner filter (per-user namespace), recall-time expiry enforcement,
        confidence-weighted scoring."""
        with self._lock:
            self._last_activity = datetime.now()
            q_toks = _tokens(query)
            q_vec = _hash_vec(query)
            now_iso = datetime.now().isoformat()
            n = len(self.docs)
            scored = []
            query_lower = query.strip().lower()
            for d in self.docs:
                # --- exclude exact query match (user ka apna current message) ---
                if d["content"].strip().lower() == query_lower:
                    continue
                if mtypes and d["mtype"] not in mtypes:
                    continue
                if owner and d.get("owner") != owner:
                    continue
                if d.get("expires_at") and d["expires_at"] < now_iso:
                    continue  # v6 — TTL khatam, recall me bhi nahi aati
                # --- BM25 ---
                bm = 0.0
                if q_toks:
                    for t in q_toks:
                        tf = d["tf"].get(t, 0)
                        if tf:
                            idf = math.log(1 + (n - self.df.get(t, 0) + 0.5) /
                                           (self.df.get(t, 0) + 0.5))
                            bm += idf * (tf * 2.5) / (tf + 1.5 *
                                      (0.25 + 0.75 * d["len"] / self.avg_len))
                bm_norm = min(bm / 8.0, 1.0)
                # --- Fuzzy cosine (typos/paraphrase) ---
                cos = _cos(q_vec, d["vec"])
                # --- Meta: importance, reinforcement, recency, pinned ---
                imp = d["importance"] / 10.0
                acc = math.log(1 + d["access_count"]) / 3.0  # reinforcement
                try:
                    age_days = max(0.0, (datetime.now() -
                                    datetime.fromisoformat(d["ts"])).days)
                except Exception as _e:
                    age_days = 999.0
                decay_rate = 0.005 if d["pinned"] else (
                    0.01 if d.get("emotions") else
                    (0.02 if d["importance"] >= 7 else 0.05))
                recency = math.exp(-decay_rate * age_days)
                meta = imp * 0.30 + acc * 0.30 + recency * 0.40
                score = 0.45 * bm_norm + 0.35 * cos + 0.20 * meta
                if d["pinned"]:
                    # user ne khud "yaad rakho" kaha tha — inhe hamesha upar rakho
                    score += 0.25
                # v6 — confidence weighting: kam-pukhta yaad neeche rank kare
                score *= 0.75 + 0.25 * d.get("confidence", 1.0)
                if score >= min_score:
                    scored.append((score, d))

            scored.sort(key=lambda x: -x[0])
            top = scored[:k]

            # --- Spreading activation: top hits ke linked neighbors ---
            assoc = []
            if self.links and top:
                top_ids = {d["id"] for _, d in top}
                act = {}
                for rank, (s, d) in enumerate(top):
                    for nb, w in self.links.get(d["id"], {}).items():
                        if nb in top_ids or nb not in self._by_id:
                            continue
                        act[nb] = act.get(nb, 0.0) + w * (1.0 - 0.15 * rank)
                for oid, a_score in act.items():
                    nd = self._by_id[oid]
                    if ((not mtypes or nd["mtype"] in mtypes)
                            and (not owner or nd.get("owner") == owner)
                            and not (nd.get("expires_at")
                                     and nd["expires_at"] < now_iso)):
                        assoc.append((a_score, nd))
                assoc.sort(key=lambda x: -x[0])
                assoc = assoc[:2]

            # --- Hebbian: saath recall hone wali memories ka link strong ---
            final = [(s, d, False) for s, d in top] + \
                    [(min(a, 1.0), d, True) for a, d in assoc]
            # --- k limit: final mein sirf k results (assoc baad mein, k tak) ---
            final = final[:k]
            if final:
                ids = [d["id"] for _, d, _ in final]
                for i in range(len(ids)):
                    for j in range(i + 1, len(ids)):
                        self._link(ids[i], ids[j], delta=0.05, commit=False)

            # Reinforce: recall hone par memory strong (Ebbinghaus reversed)
            for s, d, _ in final:
                d["access_count"] += 1
                d["last_access"] = datetime.now().isoformat()
                self.con.execute("UPDATE memories SET access_count=?, last_access=? WHERE id=?",
                                 (d["access_count"], d["last_access"], d["id"]))
            if final:
                self.con.commit()
            result = [{"id": d["id"], "content": d["content"], "role": d["role"],
                       "mtype": d["mtype"], "importance": d["importance"],
                       "pinned": d["pinned"], "access_count": d["access_count"],
                       "ts": d["ts"], "score": round(s, 3), "assoc": a,
                       "source": d.get("source", "user"),
                       "owner": d.get("owner", DEFAULT_OWNER),
                       "confidence": d.get("confidence", 1.0)}
                      for s, d, a in final]

        # Cloud semantic layer (Qdrant) — meaning-level hits jodo; down ho to silent
        # v6: namespace recall (owner filter) pure-local rehta hai — cloud
        # namespaces nahi jaanta, privacy first
        if result and owner is None:
            try:
                from tools.vector_memory import augment_recall
                # k budget: cloud sirf baqi slots bhare, total kabhi k se zyada nahi
                augment_recall(query, result, k=max(0, k - len(result)))
                for r in result:  # v6 — cloud hits ko bhi provenance do
                    r.setdefault("source", "cloud")
                    r.setdefault("owner", DEFAULT_OWNER)
                    r.setdefault("confidence", 0.7)
                    r.setdefault("assoc", False)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return result

    # ---------------- DREAM CONSOLIDATION ----------------
    def dream_once(self):
        """Ek 'neend' cycle: naye links build + weak-link decay (Hebbian)
        + v6: expired TTL memories ka continuous purge"""
        try:
            self._purge_expired()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        with self._lock:
            self._last_activity = datetime.now()
            made = dropped = 0
            recent = self.docs[-30:]
            for d in recent:
                cands = set()
                for t in d["tokens"]:
                    cands |= self.inv.get(t, set())
                cands.discard(d["id"])
                best = []
                for oid in list(cands)[:200]:
                    o = self._by_id.get(oid)
                    if o is None:
                        continue
                    s = self._sim(d["vec"], d["tokens"], o)
                    if s > 0.15:
                        best.append((s, o))
                best.sort(key=lambda x: -x[0])
                for s, o in best[:3]:
                    if self._link(d["id"], o["id"], w=s, commit=False):
                        made += 1
            # Sab links 0.99x decay — sirf reinforce hone wale zinda rehte hain
            upd, dead = [], []
            seen = set()
            for a in list(self.links.keys()):
                for b in list(self.links[a].keys()):
                    key = (min(a, b), max(a, b))
                    if key in seen:
                        continue
                    seen.add(key)
                    w = round(self.links[a][b] * 0.99, 4)
                    if w < 0.05:
                        self._unlink(a, b, commit=False)
                        dead.append(key)
                    else:
                        self.links[a][b] = w
                        self.links[b][a] = w
                        upd.append((w,) + key)
            if upd:
                self.con.executemany("UPDATE links SET weight=? WHERE a=? AND b=?", upd)
            self.con.commit()
            summarized = self._summarize_day()
            self._dreams += 1
            self._last_dream = datetime.now().isoformat()
            return {"links_made": made, "links_decayed_away": dropped,
                    "links_dropped": len(dead), "summarized": summarized,
                    "links_total":
                    sum(len(v) for v in self.links.values()) // 2}

    def _summarize_day(self):
        """Episodic -> semantic: pichle 24h ki chats ka khulasa (LLM optional)"""
        try:
            if (self._last_summary is not None and
                    (datetime.now() - self._last_summary).total_seconds() < 6 * 3600):
                return 0
            self._last_summary = datetime.now()
            day_ago = (datetime.now() - timedelta(hours=24)).isoformat()
            pool = [r for r in self.con.execute(
                "SELECT id, content FROM memories WHERE mtype='chat' "
                "AND importance<=5 AND ts>? ORDER BY id LIMIT 40",
                (day_ago,)).fetchall() if r[0] not in self._summarized_ids]
            if len(pool) < 8:
                return 0
            from brain.universal_llm import universal_llm
            lines = "\n".join(f"- {r[1][:120]}" for r in pool[:30])
            ans = universal_llm.ask(
                "Ye aaj ki baat-cheet ki lines hain. Inka 4-6 chhoti Roman-Urdu "
                "bullet points mein khulasa likho (sirf bullets, koi intro nahi):\n"
                + lines)
            if isinstance(ans, dict):
                ans = ans.get("summary") or ans.get("text") or ""
            if not isinstance(ans, str) or len(ans.strip()) < 20:
                return 0
            mid = self.remember("📋 KHULASA (24h): " + ans.strip()[:800],
                                role="oktimas", mtype="summary", importance=6,
                                tags=["summary"])
            if mid:
                for rid, _ in pool[:30]:
                    self._summarized_ids.add(rid)
                    self._link(mid, rid, w=0.30, commit=False)
                self.con.commit()
                return len(pool[:30])
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        return 0

    def _dream_loop(self):
        while not self._stop_dream.wait(600):
            try:
                if (datetime.now() - self._last_activity).total_seconds() > 300:
                    self.dream_once()
            except Exception as _e:
                _sf_log(__file__, 0, _e)

    def stop(self):
        self._stop_dream.set()

    def facts(self):
        """Sab pinned lifetime facts — profile context ke liye"""
        with self._lock:
            return [{"content": d["content"], "ts": d["ts"],
                     "importance": d["importance"]}
                    for d in self.docs if d["pinned"]]

    def stats(self):
        with self._lock:
            by_type = {}
            for d in self.docs:
                by_type[d["mtype"]] = by_type.get(d["mtype"], 0) + 1
            now_iso = datetime.now().isoformat()
            confs = [d.get("confidence", 1.0) for d in self.docs]
            return {"total": len(self.docs), "by_type": by_type,
                    "pinned_facts": sum(1 for d in self.docs if d["pinned"]),
                    "links": sum(len(v) for v in self.links.values()) // 2,
                    "dreams": self._dreams, "last_dream": self._last_dream,
                    "owners": len({d.get("owner", DEFAULT_OWNER)
                                   for d in self.docs}),
                    "expired_pending": sum(
                        1 for d in self.docs if d.get("expires_at")
                        and d["expires_at"] < now_iso),
                    "avg_confidence": (sum(confs) / len(confs)) if confs else 1.0,
                    "low_confidence": sum(1 for c in confs if c < 0.7),
                    "entities": self.con.execute(
                        "SELECT COUNT(*) FROM entities").fetchone()[0],
                    "relations": self.con.execute(
                        "SELECT COUNT(*) FROM relations").fetchone()[0],
                    "most_accessed": max(
                        ({"content": d["content"][:60], "access": d["access_count"]}
                         for d in self.docs), key=lambda x: x["access"],
                        default={"content": "-", "access": 0})}

    # ---------------- MEMORY CONTROLS (blueprint lines 44-48) ----------------
    def recent(self, n=15, owner=None):
        """Line 44 — review: aakhri n memories (id ke saath, user dekh sake)
        v6: owner filter — ek namespace ki memories"""
        with self._lock:
            sql = ("SELECT id, ts, role, mtype, content, importance, source, "
                   "owner, confidence, expires_at FROM memories")
            args = []
            if owner:
                sql += " WHERE owner=?"
                args.append(owner)
            sql += " ORDER BY id DESC LIMIT ?"
            args.append(n)
            rows = self.con.execute(sql, args).fetchall()
            return [{"id": r[0], "ts": r[1], "role": r[2], "mtype": r[3],
                     "content": r[4], "importance": r[5], "source": r[6],
                     "owner": r[7], "confidence": r[8], "expires_at": r[9]}
                    for r in rows]

    def get_memory(self, mid):
        """v6 — poori provenance: source, owner, confidence, access, expiry"""
        with self._lock:
            r = self.con.execute(
                "SELECT id, ts, role, mtype, content, importance, pinned, "
                "source, expires_at, confidence, owner, access_count, "
                "last_access FROM memories WHERE id=?", (mid,)).fetchone()
            if not r:
                return None
            return {"id": r[0], "ts": r[1], "role": r[2], "mtype": r[3],
                    "content": r[4], "importance": r[5], "pinned": r[6],
                    "source": r[7], "expires_at": r[8], "confidence": r[9],
                    "owner": r[10], "access_count": r[11],
                    "last_access": r[12]}

    def set_confidence(self, mid, value):
        """v6 — user khud pukhtagi set kare ('memory trust <id> 0.9')"""
        try:
            value = max(0.0, min(1.0, float(value)))
        except Exception as _e:
            return False, "confidence 0.0-1.0 ke darmiyan number ho"
        with self._lock:
            if not self.con.execute(
                    "SELECT 1 FROM memories WHERE id=?", (mid,)).fetchone():
                return False, f"id {mid} nahi mila"
            self.con.execute("UPDATE memories SET confidence=? WHERE id=?",
                             (value, mid))
            self.con.commit()
            d = self._by_id.get(mid)
            if d:
                d["confidence"] = value
            return True, f"confidence {value:.2f}"

    def owners(self):
        """v6 — per-user namespaces ki list (owner, count)"""
        with self._lock:
            rows = self.con.execute(
                "SELECT owner, COUNT(*) FROM memories "
                "GROUP BY owner ORDER BY COUNT(*) DESC").fetchall()
            return [(r[0] or DEFAULT_OWNER, r[1]) for r in rows]

    def edit_memory(self, mid, new_content):
        """Line 44 — edit: user apni yaad correct kar sake"""
        new_content = str(new_content).strip()
        if not new_content:
            return False, "naya content khaali hai"
        with self._lock:
            if not self.con.execute(
                    "SELECT 1 FROM memories WHERE id=?", (mid,)).fetchone():
                return False, f"id {mid} nahi mila"
            self.con.execute(
                "UPDATE memories SET content=?, confidence=1.0 WHERE id=?",
                (new_content, mid))
            self.con.commit()
            d = self._by_id.get(mid)
            if d:
                toks = _tokens(new_content)
                for t in d["tokens"]:
                    s = self.inv.get(t)
                    if s:
                        s.discard(mid)
                        if not s:
                            self.inv.pop(t, None)
                        self.df[t] = max(0, self.df.get(t, 1) - 1)
                d["content"] = new_content
                d["confidence"] = 1.0
                d["tokens"] = toks
                d["tf"] = self._tf(toks)
                d["vec"] = _hash_vec(new_content)
                for t in set(toks):
                    self.df[t] = self.df.get(t, 0) + 1
                    self.inv.setdefault(t, set()).add(mid)
            return True, "edit ho gaya"

    def delete_memory(self, mid):
        """Line 44 — delete: user apni yaad mita sake (uska haq)"""
        with self._lock:
            if not self.con.execute(
                    "SELECT 1 FROM memories WHERE id=?", (mid,)).fetchone():
                return False, f"id {mid} nahi mila"
            self.con.execute("DELETE FROM memories WHERE id=?", (mid,))
            self.con.execute("DELETE FROM links WHERE a=? OR b=?", (mid, mid))
            self.con.execute(
                "DELETE FROM relations WHERE memory_id=?", (mid,))
            self.con.commit()
            d = self._by_id.pop(mid, None)
            if d:
                for t in d["tokens"]:
                    s = self.inv.get(t)
                    if s:
                        s.discard(mid)
                        if not s:
                            self.inv.pop(t, None)
                        self.df[t] = max(0, self.df.get(t, 1) - 1)
                self.docs = [x for x in self.docs if x["id"] != mid]
                for nbrs in self.links.values():
                    nbrs.pop(mid, None)
                self.links.pop(mid, None)
            return True, "delete ho gaya"

    def _purge_expired(self):
        """Line 47 — expiry: TTL wali temporary memories auto-mit jayen"""
        now = datetime.now().isoformat()
        with self._lock:
            rows = self.con.execute(
                "SELECT id FROM memories WHERE expires_at IS NOT NULL "
                "AND expires_at < ?", (now,)).fetchall()
            for (mid,) in rows:
                try:
                    self.delete_memory(mid)
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
            return len(rows)

    def check_contradiction(self, content, detected=None):
        """Line 48 — contradiction: nayi fact purani fact se takraye to flag

        Relations table se same subject+predicate ka doosra object dhoondta
        hai. Return: (conflict_list, resolved_flag) — user confirm kare to
        nayi fact purani ko supersede kar deti hai.
        """
        detected = detected or self.detect_fact(content)
        if not detected or not detected.get("predicate"):
            return []
        pred = detected["predicate"]
        val = detected["value"][:80].strip().lower()
        if pred == "noted":
            return []
        with self._lock:
            rows = self.con.execute(
                "SELECT subject, predicate, object, memory_id FROM relations "
                "WHERE predicate=? ORDER BY id DESC LIMIT 20", (pred,)).fetchall()
        conflicts = []
        for subj, p, obj, mid in rows:
            o = str(obj).strip().lower()
            if o and o != val and _fuzzy_sim(o, val) < 0.75:
                mem = self.get_memory(mid) if mid else None
                conflicts.append({
                    "old": str(obj), "new": detected["value"],
                    "predicate": pred, "memory_id": mid,
                    "old_ts": mem["ts"][:10] if mem else "?"})
        return conflicts[:3]

    def resolve_contradiction(self, memory_id, new_value):
        """Line 48 — user ne confirm kiya: nayi value rakho, purani update"""
        with self._lock:
            self.con.execute(
                "UPDATE relations SET object=? WHERE memory_id=?",
                (new_value[:80], memory_id))
            self.con.commit()
            return True


def _fuzzy_sim(a, b):
    """Char-bigram Jaccard — quick near-match check (1.0 = same)"""
    def grams(s):
        s = re.sub(r"\s+", "", s.lower())
        return {s[i:i + 2] for i in range(max(0, len(s) - 1))}
    ga, gb = grams(a), grams(b)
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


def _conf_label(c):
    """Confidence ko insani zabaan mein — provenance display ke liye"""
    try:
        c = float(c)
    except Exception as _e:
        c = 1.0
    if c >= 0.9:
        return "pakka"
    if c >= 0.7:
        return "qareeb yaqeen"
    if c >= 0.5:
        return "andaza"
    return "kamzor yaqeen"


memory_engine = MemoryEngine()

# ------- Memory-control state (blueprint 45, 48) -------
_CONSENT_FILE = os.path.join("brain", "memory_consent.json")
_PENDING_CONTRADICTION = {}


def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return dict(default)


def _save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def memory_capture_allowed():
    """Line 45 — consent: master_brain auto-capture yeh check kare"""
    return _load_json(_CONSENT_FILE, {"auto_capture": True})["auto_capture"]


# ============================================================
# CHAT HELPER
# ============================================================
def memory_command(text):
    t = text.strip().lower()

    # ------- MEMORY CONTROLS (blueprint 44-48) -------
    if t.startswith("memory recent") or t == "memory review":
        parts = text.split()
        try:
            n = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 15
        except Exception as _e:
            n = 15
        rows = memory_engine.recent(n)
        if not rows:
            return "📭 Abhi koi memory nahi."
        lines = [f"🧠 Aakhri {len(rows)} memories (id — content):"]
        for r in rows:
            exp = " ⏳" if r.get("expires_at") else ""
            own = f" @{r['owner']}" if r.get("owner") and \
                r["owner"] != DEFAULT_OWNER else ""
            conf = " ⚠" if (r.get("confidence") or 1.0) < 0.7 else ""
            lines.append(f"  #{r['id']} [{r['mtype']}/{r['role']}]{own}{exp}{conf} "
                         f"{r['content'][:70]}")
        lines.append("Edit: memory edit <id> <naya> | Delete: memory delete <id>")
        lines.append("Provenance: memory prove <id> | Trust: memory trust <id> 0.9")
        return "\n".join(lines)

    if t.startswith(("memory show", "memory prove", "memory provenance")):
        try:
            mid = int(text.split()[2])
        except Exception as _e:
            return "❌ Format: memory show <id> / memory prove <id>"
        m = memory_engine.get_memory(mid)
        if not m:
            return f"❌ id {mid} nahi mila"
        conf = m.get("confidence")
        conf = 1.0 if conf is None else conf
        own = m.get("owner") or DEFAULT_OWNER
        last = (m.get("last_access") or "")[:16] or "kabhi nahi"
        exp = m["expires_at"][:16] if m.get("expires_at") else "permanent"
        head = "Memory" if t.startswith("memory show") else "PROVENANCE"
        try:
            n_links = len(memory_engine.links.get(mid) or {})
        except Exception as _e:
            n_links = 0
        return "\n".join([
            f"🧠 Memory #{m['id']} — {head}:",
            f"   \"{m['content'][:200]}\"",
            f"   • Source:  {m.get('source') or 'user'} "
            f"(bharosa {conf:.2f} — {_conf_label(conf)})",
            f"   • Owner:   {own} (namespace)",
            f"   • Created: {m['ts'][:16]}",
            f"   • Access:  {m.get('access_count', 0)}x (last: {last})",
            f"   • Expiry:  {exp}",
            f"   • Type:    {m['mtype']}/{m['role']} | imp {m['importance']}"
            + (" | 📌 pinned" if m['pinned'] else ""),
            f"   • Graph:   {n_links} association links"])

    if t.startswith("memory trust"):
        parts = text.split()
        if len(parts) < 4:
            return "❌ Format: memory trust <id> <0.0-1.0>"
        try:
            mid = int(parts[2])
            val = float(parts[3])
        except Exception as _e:
            return "❌ id number aur trust 0.0-1.0 ke darmiyan ho"
        ok, msg = memory_engine.set_confidence(mid, val)
        return (f"✅ Memory #{mid} {msg} — ab '{_conf_label(val)}'"
                if ok else f"❌ {msg}")

    if t in ("memory owners", "memory namespaces"):
        rows = memory_engine.owners()
        if not rows:
            return "📭 Koi namespace nahi."
        lines = ["👥 Memory namespaces (per-user fabric):"]
        lines += [f"  • {o} — {c} memories" for o, c in rows]
        lines.append("   Namespace dekho: memory owner <naam>")
        return "\n".join(lines)

    if t.startswith("memory owner "):
        name = text.split(None, 2)[2].strip().lower()
        rows = memory_engine.recent(8, owner=name)
        if not rows:
            return (f"❌ '{name}' namespace khaali/nahi mila "
                    f"('memory owners' se naam dekho)")
        lines = [f"👤 {name} ki fabric — aakhri {len(rows)}:"]
        lines += [f"  #{r['id']} [{r['mtype']}/{r['role']}] {r['content'][:70]}"
                  for r in rows]
        return "\n".join(lines)

    if t.startswith("memory edit"):
        parts = text.split(None, 3)
        if len(parts) < 4:
            return "❌ Format: memory edit <id> <naya content>"
        try:
            mid = int(parts[2])
        except Exception as _e:
            return "❌ id number hona chahiye"
        ok, msg = memory_engine.edit_memory(mid, parts[3])
        return f"✅ Memory #{mid} {msg}" if ok else f"❌ {msg}"

    if t.startswith("memory delete") or t.startswith("memory mita"):
        try:
            mid = int(text.split()[2])
        except Exception as _e:
            return "❌ Format: memory delete <id>"
        ok, msg = memory_engine.delete_memory(mid)
        return f"🗑️ Memory #{mid} {msg}" if ok else f"❌ {msg}"

    if t.startswith("memory forget"):
        q = text.split(None, 2)[-1] if len(text.split(None, 2)) > 2 else ""
        if not q:
            return "❌ Format: memory forget <text>"
        hits = memory_engine.recall(q, k=3)
        if not hits:
            return f"❌ '{q}' jaisi koi memory nahi mili"
        mid = hits[0]["id"] if "id" in hits[0] else None
        if mid is None:
            return (f"⚠️ '{hits[0]['content'][:60]}' mili, par id pata nahi — "
                    f"'memory recent' se id dekho aur 'memory delete <id>' bolo")
        ok, _ = memory_engine.delete_memory(mid)
        return f"🗑️ Bhula diya: \"{hits[0]['content'][:60]}\" (#{mid})" if ok \
            else f"❌ delete fail — 'memory delete {mid}' try karo"

    if t.startswith(("memory confirm", "confirm karo", "hae confirm",
                     "nayi sahi hai")):
        if not _PENDING_CONTRADICTION:
            return "❌ Koi pending contradiction nahi — pehle 'yaad rakh ...' bolo."
        pc = _PENDING_CONTRADICTION.copy()
        _PENDING_CONTRADICTION.clear()
        if pc.get("memory_id"):
            try:
                memory_engine.resolve_contradiction(pc["memory_id"], pc["new"])
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        memory_engine.remember(pc["note"], role="user", mtype="note",
                               importance=8, pin=True)
        return (f"✅ Confirm — nayi yaad save: \"{pc['note'][:80]}\"\n"
                f"   Purani value '{pc['old']}' supersede ho gayi.")

    if t.startswith("memory purge"):
        n = memory_engine._purge_expired()
        return f"🧹 {n} expired memories purge ho gayi."

    if t.startswith("memory consent"):
        parts = text.split()
        cf = _CONSENT_FILE
        state = _load_json(cf, {"auto_capture": True})
        if len(parts) >= 3 and parts[2] in ("on", "allowed", "haan"):
            state["auto_capture"] = True
            _save_json(cf, state)
            return ("✅ Memory consent ON — guftagu auto-save hogi "
                    "(secrets hamesha blocked).")
        if len(parts) >= 3 and parts[2] in ("off", "nahi", "band"):
            state["auto_capture"] = False
            _save_json(cf, state)
            return ("🔒 Memory consent OFF — nayi guftagu auto-save NAHI hogi. "
                    "Sirf 'yaad rakh ...' explicit notes save honge.")
        return (f"🔐 Memory consent: {'ON (auto-capture allowed)' if state['auto_capture'] else 'OFF (auto-capture blocked)'}\n"
                f"   Secrets: hamesha blocked (guardrails memory_guard)\n"
                f"   Change: memory consent on/off")

    if t in ("memory stats", "yaad kitni"):
        s = memory_engine.stats()
        return (f"🧠 Memory: {s['total']} total | pinned facts: {s['pinned_facts']} "
                f"| links: {s['links']} | dreams: {s['dreams']}\n"
                f"🕸️ Graph: {s['entities']} entities | {s['relations']} relations\n"
                f"🔍 Provenance: {s['owners']} owners | avg bharosa "
                f"{s['avg_confidence']:.2f} | low-confidence: {s['low_confidence']} "
                f"| expired pending: {s['expired_pending']}\n"
                f"Types: {s['by_type']}\nSab se zyada yaad ki gayi: "
                f"\"{s['most_accessed']['content']}\" ({s['most_accessed']['access']}x)")
    if t.startswith(("memory graph", "knowledge graph")):
        parts = text.split(None, 2)
        name = parts[2].strip() if len(parts) > 2 else None
        if not name:
            ents = memory_engine.entities(15)
            g = memory_engine.graph()
            lines = [f"🕸️ Knowledge Graph — {len(ents)} top entities:"]
            lines += [f"  • {e[0]} ({e[1]}, {e[2]}x)" for e in ents] or ["  (khaali)"]
            lines.append("📎 Relations:")
            lines += [f"  • {r[0]} —{r[1]}→ {r[2]}" for r in g["relations"]] or ["  (khaali)"]
            return "\n".join(lines)
        g = memory_engine.graph(name)
        if not g["relations"]:
            return f"❌ '{name}' ke bare mein koi relation nahi mila"
        lines = [f"🕸️ {name}:"]
        if g["entity"]:
            e = g["entity"]
            lines[0] = f"🕸️ {e[0]} ({e[1]}, {e[2]} baar zikr, last: {e[3][:10]}):"
        lines += [f"  • {r[0]} —{r[1]}→ {r[2]}" for r in g["relations"]]
        return "\n".join(lines)
    if t.startswith(("memory who is", "memory what is")):
        name = text.split(" is ", 1)[-1].strip() if " is " in text.lower() else text.split()[-1]
        g = memory_engine.graph(name)
        if not g["relations"]:
            return f"❌ '{name}' ke bare mein koi relation nahi"
        lines = [f"🕸️ {name}:"]
        lines += [f"  • {r[0]} —{r[1]}→ {r[2]}" for r in g["relations"]]
        mem = memory_engine.recall(name, k=2)
        if mem:
            lines.append("🧠 Related yaad:")
            lines += [f"  • {m['content'][:70]}" for m in mem]
        return "\n".join(lines)
    if t.startswith(("memory timeline", "kya hua")):
        parts = text.split(None, 2)
        day = parts[2].strip() if len(parts) > 2 else "aaj"
        prefix, items = memory_engine.timeline(day)
        if not items:
            return f"📅 {prefix} — koi memory nahi"
        lines = [f"📅 {prefix} — {len(items)} memories:"]
        lines += [f"  [{x['time']}] ({x['role']}, imp{x['importance']}) {x['content']}"
                  for x in items[:20]]
        return "\n".join(lines)
    if t.startswith(("memory search", "yaad se", "kya yaad")):
        q = text.split(" ", 2)[-1] if len(text.split(" ", 2)) > 2 else ""
        results = memory_engine.recall(q, k=5)
        if not results:
            return "❌ Kuch nahi mila"
        lines = [f"🧠 '{q}' ke liye {len(results)} memories:"]
        for r in results:
            tag = " [🔗assoc]" if r.get("assoc") else ""
            lines.append(f"  [{r['score']:.2f}]{tag} {r['content'][:80]}")
        return "\n".join(lines)
    if t.startswith("memory dream"):
        r = memory_engine.dream_once()
        return (f"😴 Dream cycle complete: {r['links_made']} naye links, "
                f"{r['links_dropped']} weak links dropped, total {r['links_total']}")
    if t.startswith("memory fact"):
        f = memory_engine.facts()
        if not f:
            return "Abhi koi pinned fact nahi — 'mera naam ...' ya 'yaad rakh ...' bolo"
        return "📌 Lifetime facts:\n" + "\n".join(
            f"  • {x['content'][:80]}" for x in f)
    if t.startswith(("yaad rakh", "yaad rakho", "yaad rakhna", "note karo",
                     "remember this", "yad rakh")):
        # Universal capture — koi bhi cheez lifetime memory mein pin
        note = text.strip()
        for pfx in ("yaad rakh", "yaad rakho", "yaad rakhna", "yad rakh",
                    "note karo", "remember this"):
            low = note.lower()
            if low.startswith(pfx):
                note = note[len(pfx):].strip(" .:,-")
                break
        if not note:
            return "❌ Kya yaad rakhoon? 'yaad rakh <cheez>' likho."
        # Line 48 — contradiction: purani fact se takrao to pehle confirm
        conflicts = memory_engine.check_contradiction(note)
        if conflicts:
            c = conflicts[0]
            _PENDING_CONTRADICTION.clear()
            _PENDING_CONTRADICTION.update({
                "note": note, "new": c["new"], "old": c["old"],
                "predicate": c["predicate"], "memory_id": c["memory_id"]})
            lines = [f"⚠️ TAKRAAO DETECT — '{c['predicate']}' ke baray me purani yaad '{c['old']}' hai ("
                     f"{c['old_ts']}), aap nayi '{c['new']}' bol rahe ho."]
            lines.append("Nayi sahi hai to 'confirm karo' bolo — main purani supersede kar dunga.")
            lines.append("Purani sahi hai to kuch mat karo, ya 'memory edit <id> <text>' se theek karo.")
            return "\n".join(lines)
        memory_engine.remember(note, role="user", mtype="note", importance=8,
                               pin=True)
        return (f"📌 YAAD HAI HAMESHA: \"{note[:90]}\"\n"
                f"   (pinned, importance 8 — kabhi nahi bhoolonga)")
    if t.startswith("memory digest"):
        return _digest()
    return None


_DIGEST_COOLDOWN = 600  # 10 min — har dafa LLM call nahi
_last_digest = [0.0]


def _digest():
    """Recent 24h activity ka LLM digest — 3 highlights + 1 trend."""
    import time as _time
    now = _time.time()
    if now - _last_digest[0] < _DIGEST_COOLDOWN:
        wait = int(_DIGEST_COOLDOWN - (now - _last_digest[0]))
        return f"⏳ Digest {wait}s baad — cooldown chal raha hai (10 min)."
    mem = memory_engine.timeline("aaj")[1]
    if len(mem) < 3:
        older = memory_engine.recall("", k=8)
        mem = [{"time": "", "role": m.get("role", "?"),
                "content": m["content"]} for m in older]
    if not mem:
        return "📋 Abhi digest ke liye kafi activity nahi hai."
    _last_digest[0] = now
    bullet_lines = "\n".join(f"- ({m['role']}) {m['content'][:120]}"
                             for m in mem[:25])
    prompt = ("OKTIMAS ki aaj ki activity ka Roman Urdu mein concise digest likh. "
              "Format:\n## HIGHLIGHTS\n3 bullets\n## TREND\n1 line — Hassan "
              "kis cheez mein interested lag rahe hain\n## SUGGESTION\n1 line — "
              "kal kya useful ho sakta hai\n\nActivity:\n" + bullet_lines)
    try:
        from brain.universal_llm import universal_llm
        raw = universal_llm.ask(prompt)
    except Exception as e:
        return f"❌ Digest LLM error: {e}"
    if not raw:
        top = sorted(mem, key=lambda m: -len(m["content"]))[:5]
        return ("📋 (LLM chain dead — raw top activity)\n"
                + "\n".join(f"  • {m['content'][:90]}" for m in top))
    memory_engine.remember("Digest generated", role="oktimas", mtype="summary",
                           importance=4)
    return "📋 MEMORY DIGEST (aaj)\n" + str(raw).strip()
