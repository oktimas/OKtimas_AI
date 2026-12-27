# -*- coding: utf-8 -*-
"""OKTIMAS Tool Router v4 (Wave B) — 26k+ tools me se sahi tool dhoondna.

Kaam:
    query (Roman Urdu / English) -> top-k tools, score ke saath.

Kaise:
  * BM25 (name field weight 2, desc weight 1) over `brain.tool_registry.TOOLS`
  * Roman-Urdu <-> English synonym bridge (bhejo->send, mausam->weather, ...)
  * exact tool-name phrase bonus
  * risk classification (read / write / critical) plan approval ke liye

Design rules:
  * Import halka: index pehli `search()` par banta hai (~26k docs, 1-3s),
    phir memory me cache.
  * Koi tool execute nahi hota — sirf rank aur metadata.
  * Missing/hiba query -> khaali list (fake match nahi).
"""
from __future__ import annotations

import hashlib
import math
import os
import pickle
import re
import threading
import time
from collections import Counter, defaultdict

_CACHE_VERSION = 1
_CACHE_FILE = "orchestration_v4_router_index.pkl"


def default_cache_path() -> str:
    """Persistent index cache path (env se override ho sakta hai)."""
    path = os.environ.get("OKTIMAS_ROUTER_CACHE_PATH", "").strip()
    if path:
        return path
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(root, ".agent-cache", _CACHE_FILE)


def cache_enabled() -> bool:
    return os.environ.get("OKTIMAS_ROUTER_CACHE", "1").strip().lower() not in (
        "0", "off", "false", "no")


def _tools_fingerprint(tools: dict, max_desc: int) -> str:
    """Registry content ka sha256 — cache valid hai ya nahi isi se pata chalta hai."""
    h = hashlib.sha256()
    h.update(f"v{_CACHE_VERSION}|max_desc={max_desc}|n={len(tools)}\n".encode())
    for name in sorted(tools, key=str):
        spec = tools[name] if isinstance(tools[name], dict) else {}
        desc = str(spec.get("desc") or "")[:max_desc]
        params = spec.get("params") or []
        perm = spec.get("permission") or ""
        h.update(str(name).encode("utf-8", "replace")); h.update(b"\x1f")
        h.update(desc.encode("utf-8", "replace")); h.update(b"\x1f")
        h.update("|".join(map(str, params)).encode("utf-8", "replace")); h.update(b"\x1f")
        h.update(str(perm).encode("utf-8", "replace")); h.update(b"\x1e")
    return h.hexdigest()

_TOKEN_RE = re.compile(r"[a-z0-9]+")
# camelCase words (MagicWormhole -> magic, wormhole; ElementWeb -> element, web)
_CAMEL_RE = re.compile(r"[A-Z]+(?=[A-Z][a-z]|\b)|[A-Z]?[a-z]+")


_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*")


def _camel_tokens(text: str) -> list[str]:
    """Sirf camelCase/PascalCase words ke sub-words ("MagicWormhole" -> magic, wormhole)."""
    out = []
    for word in _WORD_RE.findall(text or ""):
        parts = _CAMEL_RE.findall(word)
        if len(parts) < 2:
            continue
        for part in parts:
            t = part.lower()
            if len(t) >= 2 and t not in _STOP and not t.isdigit():
                out.append(t)
    return out

_STOP = frozenset("""
a an the is are was were be been being am do does did done
i me my mine we us our you your yours he she it its they them their
this that these those here there what which who whom whose when where why how
to of in on at by for from with as into about against between through during
before after above below up down out off over under again further then once
and or but if because so than too very can will just should now
please pls plz check kro krdo kardo karde karwa
please pls plz karo kar kro karna krna kare krein kijiye kijye
batao bata bataiye bataen batao batade batado bataye bataen
do de dein dedo dena dijiye den
mujhe mera meri mere apna apni apne tum tumhara tumhari aap aapka
hai hain hey ho hoga hogi honge kya kyaa kyon kyo kaise kaisey kaisa kaisi
ka ki ke ko se par mein main me ek ye yeh woh who is us in
bhi to hi na nahi no not
kaam karke karke waala wala wali wale chahiye chahta chahti
liye liey kuch koi sab saare sabhi baare baarey bare baat
hota hoti hote tha thi the hua hui hue
kitna kitne kitni kahan kab konsa kaunsa konsi
bhai dost
""".split())

# Roman Urdu verbs — raw token weight kam (0.45), synonyms asli intent dete hain
# (warna "File banao" wala file_create "notion page banao" ko beat kar deta hai).
_URDU_VERBS = frozenset("""
banao bana banana banado banwao
kholo khol kholna chalao chala chalana shuru
dikhao dikha dikhana dekho dekh
bhejo bhej bhejna bhejdo
likho likh likhna padho parho parh
sunao suno sun bolo bol bajao baja
dhoondo dhoondh dhoondna dhoond khojo
tarjuma anuvad mehfooz
""".split())

# Roman Urdu / English -> tool vocabulary. Weight 0.55 in scoring.
SYNONYMS: dict[str, tuple[str, ...]] = {
    # weather
    "mausam": ("weather", "temperature"),
    "garmi": ("weather", "temperature"), "sardi": ("weather", "temperature"),
    "barsaat": ("weather", "rain"), 
    "tapmaan": ("temperature", "weather"),
    "temperature": ("weather", "temperature"),
    # search / find
    "dhoondo": ("search", "find"), "dhoondh": ("search", "find"),
    "dhoondna": ("search", "find"), "khojo": ("search", "find"),
    "talash": ("search", "find"), "search": ("find", "query"),
    "find": ("search", "locate"), "khoj": ("search", "find"),
    "dhundo": ("search", "find"), "dhoond": ("search", "find"),
    # open / run / play
    "kholo": ("open", "launch"), "khol": ("open",), "kholna": ("open",),
    "chalao": ("run", "execute", "play"), "chala": ("run", "execute", "play"),
    "chalana": ("run",), "play": ("run", "media"), "bajao": ("play", "music"),
    "baja": ("play",), "shuru": ("start", "run"), "band": ("stop", "close"),
    # write / create / save
    "likho": ("write", "note"), "likh": ("write",), "likhna": ("write",),
    "banao": ("create", "make", "build"), "bana": ("create", "make"),
    "banana": ("create",), "banado": ("create",),
    "save": ("write", "store"), "mehfooz": ("save", "store"),
    # read / view / show
    "padho": ("read",), "parho": ("read",), "parh": ("read",),
    "dikhao": ("show", "list", "view"), "dikha": ("show", "view"),
    "dikhana": ("show",), "dekho": ("view", "show", "read"), "dekh": ("view",),
    "list": ("show", "list"),
    # send / message
    "bhejo": ("send",), "bhej": ("send",), "bhejna": ("send",),
    "bhejdo": ("send",), "send": ("email", "message", "post"),
    "message": ("message", "send", "chat"), "sms": ("sms", "message"),
    # translate
    "tarjuma": ("translate",), "anuvad": ("translate",),
    "translate": ("translation", "language"), "bhasha": ("language",),
    # image / screenshot / ocr
    "tasveer": ("image", "photo", "picture"), "tasvir": ("image", "photo"),
    "photo": ("image", "picture"), "picture": ("image", "photo"),
    "screen": ("screenshot", "screen"), "screenshot": ("screen", "capture"),
    "chitra": ("image", "picture"),
    # audio / speech / music / video
    "gana": ("music", "song", "audio"), "gaana": ("music", "song"),
    "sangeet": ("music", "audio"), "awaaz": ("voice", "audio", "speak"),
    "awaz": ("voice", "audio", "speak"),
    "bolo": ("speak", "say"), "bol": ("speak", "say"), "sunao": ("speak", "say"),
    "sun": ("listen", "audio"), "video": ("video", "media"), "film": ("video", "movie"),
    # files
    "file": ("file", "document"), "fail": ("file",), "folder": ("directory", "folder", "list"),
    "directory": ("folder", "list"), "path": ("file", "path"),
    # notes / memory / research
    "yaad": ("memory", "remember", "note"), "memory": ("remember", "note", "memory"),
    "note": ("notes", "memory"), "notes": ("note", "memory"),
    "research": ("research", "deep_research"), "tahqeeq": ("research",),
    # calendar / time / date
    "tareekh": ("date",), "tarikh": ("date",), "tarekh": ("date",),
    "aaj": ("today", "date"),
    "waqt": ("time", "schedule"), "time": ("schedule", "clock"),
    "meeting": ("calendar", "event", "schedule"), "event": ("calendar", "event"),
    "reminder": ("reminder", "calendar", "alarm"),
    # finance / crypto / stock
    "paisa": ("money", "currency", "finance"), "rupya": ("currency", "rupee"),
    "rupee": ("currency", "exchange"), "dollar": ("currency", "exchange"),
    "exchange": ("currency", "convert"), "crypto": ("crypto", "bitcoin", "price"),
    "bitcoin": ("crypto", "price"), "stock": ("stock", "shares"),
    # quran / islam
    "quran": ("quran", "surah"), "namaz": ("prayer", "namaz"), "prayer": ("namaz", "prayer"),
    "adhan": ("prayer", "adhan"), "surah": ("quran",), "ayat": ("quran",),
    # email
    "email": ("mail", "email"), "mail": ("email",), "inbox": ("email", "mail"),
    # dev tools
    "github": ("git", "repo", "repository"), "repo": ("repository", "github"),
    "repository": ("repo", "github"), "docker": ("container", "docker"),
    "container": ("docker", "container"), "kubernetes": ("k8s", "cluster", "pod"),
    "k8s": ("kubernetes", "cluster"), "database": ("db", "sql", "query"),
    "query": ("sql", "search", "query"), "sql": ("database", "query"),
    # apps
    "notepad": ("notepad", "text", "open"), "chrome": ("chrome", "browser", "cargo"),
    "youtube": ("video", "youtube"), "browser": ("browser", "web"),
    "website": ("web", "url", "browser"), "web": ("website", "browser", "url"),
    "url": ("website", "web", "read"), "link": ("url", "web"),
    # misc
    "hisaab": ("calculate", "math"), "hisab": ("calculate", "math"),
    "calculate": ("math", "calculator"),
    "math": ("calculate", "calculator"), "kitna": ("calculate", "how", "many"),
    "multiply": ("calculate",), "divide": ("calculate",), "subtract": ("calculate",),
    "percent": ("calculate",), "percentage": ("calculate",),
    "list": ("show", "list"),
    "kya": (), "kaam": ("task", "work"), "task": ("plan", "task"),
    "plan": ("plan", "planning"), "skills": ("skills", "agent"),
    "clipboard": ("clip", "copy", "paste"), "copy": ("clip", "clipboard"),
    # galaxy / repo info
    "batao": ("info", "describe"), "info": ("information", "details"),
    "about": ("description", "info"),
}

# tool-name tokens that signal side effects (approval needed)
_CRITICAL_WORDS = frozenset("""
format wipe shutdown reboot destroy uninstall erase factory_reset rm_rf drop_database
drop_table factory-reset poweroff halt
""".split())
_WRITE_WORDS = frozenset("""
send create write delete remove update set push run exec execute install deploy
upload post edit move rename kill start stop restart play open pay transfer buy
sell add append save download capture screenshot speak generate make build
compile launch click type fill submit publish commit merge apply patch
""".split())


def _tokens(text: str) -> list[str]:
    return [t for t in _TOKEN_RE.findall((text or "").lower())
            if len(t) >= 2 and t not in _STOP and not t.isdigit()]


# Strong semantic mappings — in par full 1.0 weight + exact tool-name bonus.
STRONG_SYNONYMS: dict[str, tuple[str, ...]] = {
    "mausam": ("weather",), "temperature": ("weather",),
    "tareekh": ("date",), "tarikh": ("date",), "tarekh": ("date",),
    "awaz": ("speak",), "awaaz": ("speak",), "sunao": ("speak",),
    "hisaab": ("calculate",), "hisab": ("calculate",), "multiply": ("calculate",),
    "divide": ("calculate",), "percent": ("calculate",),
}


def classify_risk(name: str, spec: dict | None = None) -> str:
    """read / write / critical — planner approval gate isi par chalti hai."""
    spec = spec or {}
    if (name or "").startswith("galaxy_"):
        return "read"  # galaxy ops info/probe/guide/locate/plan/run (run gated)
    perm = (spec.get("permission") or "").strip().lower()
    if perm in ("read-only", "readonly", "read", "low"):
        return "read"
    if perm in ("high-risk", "high_risk", "critical", "danger"):
        return "critical"
    if perm in ("write", "medium", "sensitive"):
        return "write"
    parts = set(re.split(r"[^a-z0-9]+", (name or "").lower()))
    joined = (name or "").lower().replace("_", " ")
    if parts & _CRITICAL_WORDS or any(w in joined for w in ("factory reset", "rm -rf")):
        return "critical"
    if parts & _WRITE_WORDS:
        return "write"
    return "read"


class ToolRouter:
    """BM25 tool router. Index lazy + thread-safe + persistent cache."""

    def __init__(self, tools: dict | None = None, max_desc: int = 320,
                 cache_path: str | None = None, use_cache: bool = True):
        self._tools = tools
        self._max_desc = max_desc
        self._lock = threading.Lock()
        self._ready = False
        self._names: list[str] = []
        self._descs: list[str] = []
        self._params: list[list] = []
        self._risks: list[str] = []
        self._dl: list[float] = []
        self._avgdl = 1.0
        self._postings: dict[str, list[tuple[int, float]]] = {}
        self._idf: dict[str, float] = {}
        self._phrase_names: list[tuple[int, str]] = []
        self._name_idx: dict[str, int] = {}
        self._norm_names: list[str] = []
        self._built_in: float | None = None
        self._cache_path = cache_path
        self.use_cache = use_cache
        self._cache_state = "none"  # hit | built | disabled | none

    # ------------------------------------------------------------------ index
    def _tools_map(self) -> dict:
        if self._tools is not None:
            return self._tools
        from brain.tool_registry import TOOLS  # lazy — registry import heavy hai
        self._tools = TOOLS
        return TOOLS

    def _resolve_cache_path(self) -> str:
        return self._cache_path or default_cache_path()

    def _load_cache(self, tools: dict, fp: str) -> bool:
        """Disk cache load karo agar fingerprint match kare. Corrupt/mismatch -> False."""
        path = self._resolve_cache_path()
        if not os.path.exists(path):
            return False
        with open(path, "rb") as fh:
            data = pickle.loads(fh.read())
        if not isinstance(data, dict):
            return False
        if data.get("v") != _CACHE_VERSION or data.get("fp") != fp:
            return False
        if data.get("tool_count") != len(tools):
            return False
        self._names = data["names"]
        self._descs = data["descs"]
        self._params = data["params"]
        self._risks = data["risks"]
        self._dl = data["dl"]
        self._avgdl = data["avgdl"]
        self._postings = data["postings"]
        self._idf = data["idf"]
        self._phrase_names = data["phrase_names"]
        self._name_idx = data["name_idx"]
        self._norm_names = data["norm_names"]
        return True

    def _save_cache(self, tools: dict, fp: str) -> None:
        path = self._resolve_cache_path()
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        data = {
            "v": _CACHE_VERSION, "fp": fp, "tool_count": len(tools),
            "built_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "names": self._names, "descs": self._descs, "params": self._params,
            "risks": self._risks, "dl": self._dl, "avgdl": self._avgdl,
            "postings": self._postings, "idf": self._idf,
            "phrase_names": self._phrase_names, "name_idx": self._name_idx,
            "norm_names": self._norm_names,
        }
        tmp = f"{path}.tmp{os.getpid()}"
        with open(tmp, "wb") as fh:
            fh.write(pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL))
        os.replace(tmp, path)

    def _build_index(self, tools: dict) -> None:
        postings: dict[str, list[tuple[int, float]]] = defaultdict(list)
        for idx, (name, spec) in enumerate(tools.items()):
            spec = spec if isinstance(spec, dict) else {}
            desc = (spec.get("desc") or "")[: self._max_desc]
            tf: Counter = Counter()
            for t in _tokens(name.replace("_", " ")):
                tf[t] += 2.0
            for t in _tokens(desc):
                tf[t] += 1.0
            for t in _camel_tokens(desc):
                tf[t] += 0.7  # camel-split alias (MagicWormhole -> magic+wormhole)
            self._names.append(name)
            self._descs.append(desc)
            self._params.append(list(spec.get("params") or []))
            self._risks.append(classify_risk(name, spec))
            self._dl.append(sum(tf.values()) or 1.0)
            for term, w in tf.items():
                postings[term].append((idx, w))
            phrase = name.replace("_", " ").strip()
            if len(phrase) >= 3:
                self._phrase_names.append((idx, phrase))
            self._name_idx[name.lower()] = idx
            self._norm_names.append(name.lower().replace("_", ""))

        n = len(self._names) or 1
        self._avgdl = sum(self._dl) / n
        # bohat common terms (integration/info/oktimas...) index me na rakho
        limit_df = max(50, int(n * 0.35))
        self._postings = {}
        for term, lst in postings.items():
            df = len(lst)
            if df > limit_df:
                continue
            self._postings[term] = lst
            self._idf[term] = math.log(1.0 + (n - df + 0.5) / (df + 0.5))

    def ensure(self) -> None:
        if self._ready:
            return
        with self._lock:
            if self._ready:
                return
            t0 = time.time()
            tools = self._tools_map()
            use_cache = self.use_cache and cache_enabled()
            fp = ""
            if use_cache:
                try:
                    fp = _tools_fingerprint(tools, self._max_desc)
                    if self._load_cache(tools, fp):
                        self._ready = True
                        self._built_in = round(time.time() - t0, 2)
                        self._cache_state = "hit"
                        return
                except Exception:  # noqa: BLE001 — corrupt cache = rebuild, crash nahi
                    fp = ""
            self._build_index(tools)
            self._ready = True
            self._built_in = round(time.time() - t0, 2)
            self._cache_state = "built" if use_cache else "disabled"
            if use_cache and fp:
                try:
                    self._save_cache(tools, fp)
                except Exception:  # noqa: BLE001 — cache write fail ho to bhi router chalta hai
                    pass

    @property
    def tool_count(self) -> int:
        self.ensure()
        return len(self._names)

    @property
    def build_seconds(self) -> float | None:
        return self._built_in

    def stats(self) -> dict:
        self.ensure()
        return {"tools": len(self._names),
                "index_terms": len(self._postings),
                "build_seconds": self._built_in,
                "cache": self._cache_state,
                "avg_doc_len": round(self._avgdl, 2)}

    # ----------------------------------------------------------------- search
    def search(self, query: str, k: int = 5, min_score: float = 0.05,
               risks: set[str] | None = None) -> list[dict]:
        self.ensure()
        q_raw = _tokens(query)
        if not q_raw:
            return []
        weights: Counter = Counter()
        syn_only: set[str] = set()
        for t in q_raw:
            # Roman Urdu verbs ka raw match kam karo (generic "banao" noise)
            weights[t] += 0.45 if t in _URDU_VERBS else 1.0
            strong = STRONG_SYNONYMS.get(t, ())
            for syn in strong:
                weights[syn] += 1.0
                if syn != t:
                    syn_only.add(syn)
            for syn in SYNONYMS.get(t, ()):
                if syn != t and syn not in strong:
                    weights[syn] += 0.6
                    syn_only.add(syn)
        scores: dict[int, float] = defaultdict(float)
        for term, w in weights.items():
            lst = self._postings.get(term)
            if not lst:
                continue
            idf = self._idf[term]
            for idx, tf in lst:
                dl = self._dl[idx]
                denom = tf + 1.2 * (0.25 + 0.75 * dl / self._avgdl)
                scores[idx] += w * idf * (tf * 2.2) / denom

        # synonym jo bilkul tool ka naam hai (mausam->weather, tareekh->date) —
        # us tool ko domain bonus, warna generic "banao" jaise verbs jeet jate hain
        for syn in syn_only:
            idx = self._name_idx.get(syn)
            if idx is not None:
                scores[idx] += 3.0

        # exact name phrase bonus ("weather", "github search", "hyprland" ...)
        qtext = " " + " ".join(q_raw) + " "
        for idx, phrase in self._phrase_names:
            if len(phrase) < 4:
                continue
            if f" {phrase} " in qtext:
                # single word name ("magic") ko itna bonus na do ke topic dab jaye
                scores[idx] += (2.0 if " " not in phrase else 4.0)

        # joined-pair bonus: "magic wormhole" -> "magicwormhole" (MagicWormhole)
        compact_pairs = []
        for a, b in zip(q_raw, q_raw[1:]):
            joined = a + b
            if len(joined) >= 6:
                compact_pairs.append(joined)
        if compact_pairs:
            for idx, norm in enumerate(self._norm_names):
                for pair in compact_pairs:
                    if pair in norm:
                        scores[idx] += 4.0
                        break

        ranked = sorted(scores.items(), key=lambda kv: -kv[1])
        out: list[dict] = []
        for idx, sc in ranked:
            if sc < min_score:
                break
            risk = self._risks[idx]
            if risks and risk not in risks:
                continue
            out.append({
                "tool": self._names[idx],
                "score": round(sc, 3),
                "risk": risk,
                "params": self._params[idx],
                "desc": self._descs[idx][:160],
            })
            if len(out) >= k:
                break
        return out

    def get_tool(self, name: str) -> dict | None:
        """Tool ka registry spec (existence check ke liye)."""
        tools = self._tools_map()
        spec = tools.get(name)
        return spec if isinstance(spec, dict) else None

    def risk_of(self, name: str) -> str:
        spec = self.get_tool(name)
        return classify_risk(name, spec)


_router: ToolRouter | None = None
_router_lock = threading.Lock()


def get_router() -> ToolRouter:
    """Process-wide shared router (index ek dafa banta hai)."""
    global _router
    if _router is None:
        with _router_lock:
            if _router is None:
                _router = ToolRouter()
    return _router


__all__ = ["ToolRouter", "get_router", "classify_risk", "SYNONYMS"]
