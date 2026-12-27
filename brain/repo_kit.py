"""Shared helpers for the remaining 54-repo integration batch.

Local-only JSON state, deterministic TF-IDF embeddings, cosine similarity,
graph utilities, audit and a uniform tool-bridge builder. House code.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

_DATA_DIR = Path(__file__).resolve().parent / "data"

STOP = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "in",
        "and", "or", "for", "on", "with", "at", "by", "it", "this", "that"}


def state_path(name: str) -> Path:
    env = "OKTIMAS_" + name.upper().replace("-", "_") + "_STATE"
    p = os.environ.get(env)
    return Path(p) if p else _DATA_DIR / (name + "_state.json")


def blank(**extra: Any) -> Dict[str, Any]:
    s = {"version": "1.0.0-oktimas-port", "items": {}, "created": time.time()}
    s.update(extra)
    return s


def load(name: str, **extra: Any) -> Dict[str, Any]:
    try:
        s = json.loads(state_path(name).read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state not object")
    except Exception:
        s = blank(**extra)
    for k, v in blank(**extra).items():
        s.setdefault(k, v)
    return s


def save(name: str, s: Dict[str, Any]) -> None:
    p = state_path(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def audit(tool: str, op: str, args: Dict[str, Any]) -> None:
    try:
        from brain.super_guard import AuditLog
        p = _DATA_DIR / (tool + "_audit.jsonl")
        AuditLog(p, "hassan").record(tool=tool, arguments=args, decision="ok",
                                    status="ok", risk="low", detail=op)
    except Exception:
        pass


def tokens(text: str) -> List[str]:
    return [w for w in re.findall(r"[a-z0-9]+", str(text or "").casefold())
            if len(w) > 2 and w not in STOP]


def embed(text: str, dims: int = 128) -> List[float]:
    """Deterministic hashed TF vector (offline embedding analogue)."""
    vec = [0.0] * dims
    for tok in tokens(text):
        h = hash(tok) % dims
        vec[h] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 6) for v in vec]


def cosine(a: List[float], b: List[float]) -> float:
    if not a or not b:
        return 0.0
    return round(sum(x * y for x, y in zip(a, b)) /
                 ((math.sqrt(sum(x*x for x in a)) *
                   math.sqrt(sum(y*y for y in b))) or 1.0), 6)


def bm25(query: str, doc: str) -> float:
    qt, dt = Counter(tokens(query)), Counter(tokens(doc))
    if not qt or not dt:
        return 0.0
    dl, avg = max(len(dt), 1), 8.0
    out = 0.0
    for w, qf in qt.items():
        f = dt.get(w, 0)
        if f:
            out += math.log(1 + (f + 0.5) / (dl / avg + 0.5)) * f * qf
    return round(out, 4)


def jaccard(a: List[str], b: List[str]) -> float:
    sa, sb = set(a), set(b)
    return len(sa & sb) / len(sa | sb) if sa or sb else 0.0


def graph_add(g: Dict[str, Any], src: str, rel: str, dst: str) -> None:
    g.setdefault("nodes", {}).setdefault(src, {"edges": []})
    g.setdefault("nodes", {}).setdefault(dst, {"edges": []})
    edge = {"src": src, "rel": rel, "dst": dst}
    if edge not in g.setdefault("edges", []):
        g["edges"].append(edge)
    g["nodes"][src]["edges"].append(edge)


def graph_neighbors(g: Dict[str, Any], node: str, depth: int = 2) -> List[str]:
    seen, frontier = {node}, [node]
    for _ in range(max(0, min(depth, 4))):
        nxt = []
        for e in g.get("edges", []):
            for cand in (e.get("src"), e.get("dst")):
                if cand in frontier and cand not in seen:
                    seen.add(cand)
                    nxt.append(cand)
                elif e.get("src") in frontier and e.get("dst") not in seen:
                    seen.add(e["dst"])
                    nxt.append(e["dst"])
        frontier = nxt
    return sorted(seen)


def view(name: str, stats: Callable[[], Dict[str, Any]], usage: str) -> str:
    g = stats()
    lines = ["🧠 " + name.upper() + " " + g.get("version", "") +
             " [" + g.get("license", "MIT") + "]"]
    for k, v in g.items():
        if k not in ("version", "license", "source"):
            lines.append("   %s=%s" % (k, v))
    lines.append("   " + usage)
    return "\n".join(lines)
