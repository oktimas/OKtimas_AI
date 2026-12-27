"""Repo Bridge — house core for the 550-repo native integration programme.

Har integrated repository ka module ek hi contract follow karta hai:

    <slug>_get_info()            -> dict  (name, url, license, tier, ops)
    <slug>_available()           -> bool  (optional upstream package present?)
    <slug>_run(op, **kwargs)     -> dict  (real, offline, deterministic work)
    <slug>_memory_add(text, ns)  -> str   (OKTIMAS memory layer write)
    <slug>_memory_search(q, ns)  -> list  (OKTIMAS memory layer read)

Ye module sirf house code hai (koi upstream source copy nahi).  Har upstream
repo ka kaam uske public paper / API contract ke mutabiq dobara likha gaya hai,
taake license + redistribution clean rahe.  Attribution har integration file ke
header mein maujood hai.

State: brain/data/<slug>_state.json  (per-repo, atomic writes, size capped)
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence

DATA_DIR = Path(__file__).resolve().parent / "data"

STOP = {
    "the", "a", "an", "and", "or", "of", "in", "on", "at", "to", "for", "with",
    "by", "from", "is", "are", "was", "were", "be", "been", "as", "that",
    "this", "it", "its", "into", "than", "then", "so", "such", "via", "per",
}

MAX_TEXT = 20_000
MAX_ITEMS = 500


# --------------------------------------------------------------------------- #
# basic hygiene
# --------------------------------------------------------------------------- #
def _now() -> float:
    return round(time.time(), 3)


def clean(text: Any, limit: int = MAX_TEXT) -> str:
    """Str coercion + control-character strip + hard length cap (never raises)."""
    try:
        s = "" if text is None else str(text)
    except Exception:
        s = ""
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s[:limit]


def tokens(text: Any) -> List[str]:
    return [w for w in re.findall(r"[a-z0-9]+", clean(text).casefold())
            if len(w) > 2 and w not in STOP]


def split_units(text: Any) -> List[str]:
    """Split into sentences/lines/paragraphs — first non-empty granularity."""
    body = clean(text)
    for pattern in (r"(?<=[.!?])\s+", r"\n+", r";\s+"):
        parts = [p.strip() for p in re.split(pattern, body) if p.strip()]
        if len(parts) > 1:
            return parts
    return [body.strip()] if body.strip() else []


def clamp(value: Any, low: float, high: float, default: float = 0.0) -> float:
    """Float coercion with clamp + default on junk."""
    try:
        v = float(value)
    except Exception:
        v = float(default)
    if math.isnan(v) or math.isinf(v):
        v = float(default)
    return round(max(low, min(high, v)), 4)


def int_in(value: Any, low: int, high: int, default: int) -> int:
    try:
        v = int(float(value))
    except Exception:
        v = default
    return max(low, min(high, v))


# --------------------------------------------------------------------------- #
# text science (deterministic, offline)
# --------------------------------------------------------------------------- #
def embed(text: Any, dims: int = 128) -> List[float]:
    """Hashed bag-of-words vector: stable, dependency-free embedding analogue."""
    vec = [0.0] * dims
    for tok in tokens(text):
        h = 0
        for ch in tok:
            h = (h * 31 + ord(ch)) % 1_000_003
        vec[h % dims] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if not na or not nb:
        return 0.0
    return round(dot / (na * nb), 6)


def bm25_score(query: Any, doc: Any, k1: float = 1.5, b: float = 0.75,
               avg_len: float = 12.0) -> float:
    """Okapi BM25 (single-document form) for ranking without a corpus."""
    qt, dt = Counter(tokens(query)), Counter(tokens(doc))
    if not qt or not dt:
        return 0.0
    dl = max(len(dt), 1)
    score = 0.0
    for term, qf in qt.items():
        f = dt.get(term, 0)
        if not f:
            continue
        idf = math.log(1.0 + (1.0 / (f + 0.5)))
        denom = f + k1 * (1 - b + b * (dl / max(avg_len, 1.0)))
        score += idf * (f * (k1 + 1) / denom) * qf
    return round(score, 4)


def jaccard(a: Any, b: Any) -> float:
    sa, sb = set(tokens(a)), set(tokens(b))
    if not sa and not sb:
        return 0.0
    return round(len(sa & sb) / len(sa | sb), 6)


def overlap_ratio(query: Any, doc: Any) -> float:
    q, d = set(tokens(query)), set(tokens(doc))
    if not q:
        return 0.0
    return round(len(q & d) / len(q), 6)


def keywords(text: Any, n: int = 8) -> List[str]:
    counts = Counter(tokens(text))
    return [w for w, _ in counts.most_common(max(1, min(n, 50)))]


def summarize_lines(text: Any, max_lines: int = 5) -> List[str]:
    """Lead-plus-score extractive summary (position + keyword density)."""
    units = split_units(text)
    if not units:
        return []
    kw = set(keywords(text, 20))
    scored = []
    for idx, unit in enumerate(units):
        dens = len(set(tokens(unit)) & kw) / (len(tokens(unit)) or 1)
        pos = 1.0 / (1 + idx)
        scored.append((round(0.65 * dens + 0.35 * pos, 4), idx, unit))
    scored.sort(reverse=True)
    keep = sorted(scored[: max(1, min(max_lines, 20))], key=lambda x: x[1])
    return [u for _, _, u in keep]


def truncate_words(text: Any, words: int) -> str:
    parts = clean(text).split()
    limit = max(1, min(int(words or 1), 4000))
    return " ".join(parts[:limit]) + ("…" if len(parts) > limit else "")


def stable_bucket(key: Any, buckets: int = 100) -> int:
    """Deterministic hash bucket (reproducible sampling / sharding)."""
    h = 0
    for ch in clean(key):
        h = (h * 131 + ord(ch)) % 1_000_003
    return h % max(1, buckets)


def seeded_pick(items: Sequence[Any], seed: Any, count: int = 1) -> List[Any]:
    """Deterministic pseudo-random pick (no RNG state, reproducible runs)."""
    seq = list(items)
    if not seq:
        return []
    n = max(0, min(int(count), len(seq)))
    ordered = sorted(seq, key=lambda x: stable_bucket(str(seed) + "|" + str(x)))
    return ordered[:n]


# --------------------------------------------------------------------------- #
# graph helpers
# --------------------------------------------------------------------------- #
def graph_init() -> Dict[str, Any]:
    return {"nodes": {}, "edges": []}


def graph_add(g: Dict[str, Any], src: Any, rel: Any, dst: Any) -> Dict[str, Any]:
    s, r, d = clean(src, 200), clean(rel, 80), clean(dst, 200)
    if not s or not d:
        return g
    g.setdefault("nodes", {}).setdefault(s, {"label": s})
    g.setdefault("nodes", {}).setdefault(d, {"label": d})
    edge = {"src": s, "rel": r or "related", "dst": d}
    g.setdefault("edges", [])
    if edge not in g["edges"] and len(g["edges"]) < 5000:
        g["edges"].append(edge)
    return g


def graph_neighbors(g: Dict[str, Any], node: Any, depth: int = 2) -> List[str]:
    label = clean(node, 200)
    depth = int_in(depth, 0, 4, 2)
    seen, frontier = {label}, [label]
    edges = g.get("edges", []) if isinstance(g, dict) else []
    for _ in range(depth):
        nxt: List[str] = []
        for e in edges:
            if e.get("src") in frontier and e.get("dst") not in seen:
                seen.add(e["dst"]); nxt.append(e["dst"])
            elif e.get("dst") in frontier and e.get("src") not in seen:
                seen.add(e["src"]); nxt.append(e["src"])
        if not nxt:
            break
        frontier = nxt
    seen.discard(label)
    return sorted(seen)


def graph_paths(g: Dict[str, Any], src: Any, dst: Any, max_depth: int = 5,
                limit: int = 20) -> List[List[str]]:
    """BFS enumeration of simple paths (bounded) — planning / provenance graphs."""
    start, goal = clean(src, 200), clean(dst, 200)
    if not start or not goal:
        return []
    adj: Dict[str, List[str]] = {}
    for e in (g.get("edges", []) if isinstance(g, dict) else []):
        adj.setdefault(e.get("src"), []).append(e.get("dst"))
        adj.setdefault(e.get("dst"), []).append(e.get("src"))
    depth_cap = int_in(max_depth, 1, 8, 5)
    found: List[List[str]] = []
    queue: List[List[str]] = [[start]]
    while queue and len(found) < int_in(limit, 1, 100, 20):
        path = queue.pop(0)
        node = path[-1]
        if node == goal:
            found.append(path)
            continue
        if len(path) > depth_cap:
            continue
        for nxt in adj.get(node, []):
            if nxt not in path:
                queue.append(path + [nxt])
    return found


# --------------------------------------------------------------------------- #
# per-repo state (atomic, capped, faults contained)
# --------------------------------------------------------------------------- #
def state_path(slug: str) -> Path:
    env = "OKTIMAS_" + re.sub(r"[^A-Za-z0-9]+", "_", slug).upper() + "_STATE"
    override = os.environ.get(env)
    if override:
        return Path(override)
    return DATA_DIR / (re.sub(r"[^a-z0-9]+", "_", slug.lower()) + "_state.json")


def state_load(slug: str) -> Dict[str, Any]:
    p = state_path(slug)
    base: Dict[str, Any] = {"version": "1.0.0-oktimas", "slug": slug, "items": [], "created": _now()}
    try:
        raw = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw.setdefault("items", [])
            base.update(raw)
    except Exception:
        pass
    return base


def state_save(slug: str, state: Dict[str, Any]) -> bool:
    p = state_path(slug)
    try:
        items = state.get("items")
        if isinstance(items, list) and len(items) > MAX_ITEMS:
            state["items"] = items[-MAX_ITEMS:]
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, p)
        return True
    except Exception:
        return False


# --------------------------------------------------------------------------- #
# memory + info contracts
# --------------------------------------------------------------------------- #
def memory_add(slug: str, text: Any, namespace: str = "") -> str:
    """Store one item for a repo namespace; returns a short human line."""
    body = clean(text).strip()
    if len(body) < 3:
        return "❌ Memory text do (min 3 chars)."
    ns = clean(namespace, 80).strip().casefold() or slug
    state = state_load(slug)
    items = state["items"]
    sig = sorted(set(tokens(body)))
    for item in items:
        if item.get("ns") == ns and item.get("sig") == sig:
            return "♻️ DUPLICATE — already stored as %s [%s]" % (item.get("id"), ns)
    mid = "M-%s-%d" % (re.sub(r"[^a-z0-9]+", "", slug.lower())[:10], len(items) + 1)
    items.append({"id": mid, "ns": ns, "text": body[:4000], "sig": sig,
                  "salience": round(len(set(tokens(body))) / 10.0, 3), "t": _now()})
    state_save(slug, state)
    return "🧠 %s [%s] %s" % (mid, ns, truncate_words(body, 24))


def memory_search(slug: str, query: Any, namespace: str = "", k: int = 3) -> List[Dict[str, Any]]:
    """Ranked retrieval over stored items (BM25 + overlap + salience blend)."""
    q = clean(query).strip()
    if not q:
        return []
    ns = clean(namespace, 80).strip().casefold()
    state = state_load(slug)
    scored: List[Dict[str, Any]] = []
    for item in state.get("items", []):
        if ns and item.get("ns") != ns:
            continue
        text = item.get("text", "")
        score = (0.55 * bm25_score(q, text) + 0.30 * overlap_ratio(q, text)
                 + 0.15 * float(item.get("salience") or 0))
        if score > 0:
            scored.append({"id": item.get("id"), "ns": item.get("ns"),
                           "score": round(score, 4), "text": truncate_words(text, 60)})
    scored.sort(key=lambda r: r["score"], reverse=True)
    return scored[: int_in(k, 1, 50, 3)]


def memory_list(slug: str, namespace: str = "") -> List[Dict[str, Any]]:
    ns = clean(namespace, 80).strip().casefold()
    return [i for i in state_load(slug).get("items", [])
            if not ns or i.get("ns") == ns][-50:]


def info_of(spec: Dict[str, Any], ops: Sequence[str],
            available: bool = True, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Standard discovery payload every integration returns."""
    out = {
        "name": spec.get("name", spec.get("slug", "unknown")),
        "slug": spec.get("slug"),
        "url": "https://github.com/" + str(spec.get("slug", "")),
        "license": spec.get("license", "unverified"),
        "tier": spec.get("tier", "native"),
        "domain": spec.get("domain", ""),
        "available": bool(available),
        "offline": True,
        "ops": list(ops),
        "memory_namespace": spec.get("slug"),
    }
    if extra:
        out.update(extra)
    return out


def unavailable(slug: str, op: str, need: str = "") -> Dict[str, Any]:
    return {"ok": False, "slug": slug, "op": op, "available": False,
            "error": "optional upstream runtime not installed" + (": " + need if need else ""),
            "hint": "Native offline path: op='demo' | 'info' | 'add' | 'search'."}


def guard(fn: Callable[..., Any], slug: str, op: str) -> Callable[..., Any]:
    """Wrap an op so a bad argument can never raise into the agent loop."""
    def inner(**kwargs: Any) -> Any:
        try:
            return fn(**kwargs)
        except Exception as exc:  # noqa: BLE001 — honest failure payload
            return {"ok": False, "slug": slug, "op": op,
                    "error": "%s: %s" % (type(exc).__name__, exc)}
    return inner


def note(slug: str, op: str, detail: str) -> None:
    """Best-effort audit trail (never blocks the caller)."""
    try:
        from brain.super_guard import AuditLog  # type: ignore
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        AuditLog(DATA_DIR / "repo_bridge_audit.jsonl", "hassan").record(
            tool="repo:" + slug, arguments={"op": op}, decision="ok",
            status="ok", risk="low", detail=clean(detail, 200))
    except Exception:
        pass


__all__ = [
    "clean", "tokens", "split_units", "clamp", "int_in", "embed", "cosine",
    "bm25_score", "jaccard", "overlap_ratio", "keywords", "summarize_lines",
    "truncate_words", "stable_bucket", "seeded_pick", "graph_init", "graph_add",
    "graph_neighbors", "graph_paths", "state_load", "state_save", "state_path",
    "memory_add", "memory_search", "memory_list", "info_of", "unavailable",
    "guard", "note", "DATA_DIR",
]
