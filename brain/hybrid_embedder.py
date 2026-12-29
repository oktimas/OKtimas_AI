# -*- coding: utf-8 -*-
"""Hybrid semantic embedder layer (Wave B backlog #4).

Goal: paraphrase-robust retrieval over tool registry. Uses sentence-transformers
when installed (dense embeddings); otherwise falls back to TF-IDF word n-grams
(sklearn). Pure read-only, no network at query time after model cache.

This module is intentionally OPTIONAL and never breaks the router: if neither
backend is available, `available()` returns False and callers keep using BM25.
"""
from __future__ import annotations

import os
from typing import Any

_BACKEND = None  # "st" | "tfidf" | None
_MODEL = None
_VECTORIZER = None
_MATRIX = None
_NAMES: list[str] = []


def _try_sentence_transformers():
    global _BACKEND, _MODEL
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore
        name = os.environ.get("OKTIMAS_EMBED_MODEL", "all-MiniLM-L6-v2")
        _MODEL = SentenceTransformer(name)
        _BACKEND = "st"
        return True
    except Exception:  # noqa: BLE001
        return False


def _try_tfidf(corpus):
    global _BACKEND, _VECTORIZER, _MATRIX
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer  # type: ignore
        _VECTORIZER = TfidfVectorizer(analyzer="word", ngram_range=(1, 2),
                                      min_df=2, max_features=20000)
        _MATRIX = _VECTORIZER.fit_transform(corpus)
        _BACKEND = "tfidf"
        return True
    except Exception:  # noqa: BLE001
        return False


def build(corpus: list[str]) -> bool:
    """Build embedding index over `corpus`. Returns True if a backend works."""
    global _NAMES
    _NAMES[:] = []  # names optional; callers may pass names separately via build_with_names
    if _try_sentence_transformers():
        return True
    return _try_tfidf(corpus)


def build_with_names(names: list[str], descs: list[str]) -> bool:
    global _NAMES
    corpus = [f"{n.replace('_', ' ')} {d}" for n, d in zip(names, descs)]
    _NAMES[:] = list(names)
    if _try_sentence_transformers():
        try:
            global _MATRIX
            from numpy import ndarray  # noqa: F401
            _MATRIX = _MODEL.encode(corpus, show_progress_bar=False,
                                    convert_to_numpy=True)
        except Exception:  # noqa: BLE001
            pass
        return True
    return _try_tfidf(corpus)


def available() -> bool:
    return _BACKEND is not None


def backend() -> str:
    return _BACKEND or "none"


def similarity(query: str, corpus: list[str] | None = None):
    """Return list of (index, score) sorted desc. Empty if unavailable."""
    if _BACKEND is None:
        return []
    try:
        if _BACKEND == "st":
            import numpy as np
            from sklearn.metrics.pairwise import cosine_similarity as cos
            qv = _MODEL.encode([query], convert_to_numpy=True)
            sims = cos(qv, _MATRIX).ravel()
        else:
            from sklearn.metrics.pairwise import cosine_similarity as cos
            qv = _VECTORIZER.transform([query])
            sims = cos(qv, _MATRIX).ravel()
        import numpy as np
        order = np.argsort(sims)[::-1]
        return [(int(i), float(sims[i])) for i in order]
    except Exception:  # noqa: BLE001
        return []


def rerank(query: str, items: list[dict], key: str = "tool",
           top_k: int = 10) -> list[dict]:
    """Rerank a list of dicts by semantic similarity to query. No-op if unavailable."""
    if _BACKEND is None or not items:
        return items[:top_k]
    corpus = [str(it.get(key, "")) + " " + str(it.get("desc", "")) for it in items]
    # ensure index built over these items
    build(corpus)
    sims = similarity(query)
    if not sims:
        return items[:top_k]
    score_map = {i: s for i, s in sims}
    ranked = sorted(items, key=lambda it: -score_map.get(items.index(it), 0.0))
    return ranked[:top_k]


def stats() -> dict:
    return {
        "backend": backend(),
        "available": available(),
        "indexed": len(_NAMES) if _NAMES else (getattr(_MATRIX, "shape", [0])[0] if _MATRIX is not None else 0),
        "model": os.environ.get("OKTIMAS_EMBED_MODEL", "all-MiniLM-L6-v2"),
    }


def hybrid_embedder_command(text: str = "") -> str:
    t = (text or "").strip().lower()
    if t in ("", "stats", "status"):
        s = stats()
        return (f"🔍 HYBRID EMBEDDER: backend={s['backend']} available={s['available']} "
                f"indexed={s['indexed']} model={s['model']}")
    if t.startswith("build"):
        from brain.tool_registry import TOOLS
        names = list(TOOLS)
        descs = [(TOOLS[n].get("desc") or "")[:320] for n in names]
        ok = build_with_names(names, descs)
        return f"{'✅' if ok else '❌'} build: backend={backend()} indexed={len(names)}"
    if t.startswith("test "):
        q = t[5:].strip()
        if not available():
            # build on demand
            from brain.tool_registry import TOOLS
            names = list(TOOLS)
            descs = [(TOOLS[n].get("desc") or "")[:320] for n in names]
            build_with_names(names, descs)
        res = similarity(q)[:5]
        if not res:
            return "❌ no results (backend unavailable)"
        from brain.tool_registry import TOOLS
        names = list(TOOLS)
        lines = [f"🔍 top-5 for {q!r}:"]
        for idx, sc in res:
            lines.append(f"   {names[idx]}  {sc:.3f}")
        return "\n".join(lines)
    return ("🔍 HYBRID EMBEDDER commands:\n"
            "   hybrid_embedder stats\n"
            "   hybrid_embedder build\n"
            "   hybrid_embedder test <query>\n"
            "Backend: sentence-transformers if installed, else TF-IDF fallback.")


__all__ = ["build", "build_with_names", "available", "backend", "similarity",
           "rerank", "stats", "hybrid_embedder_command"]
