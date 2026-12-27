"""continue (continuedev/continue) integration — Wave-6A Repo #3.

House-pattern module: continue ka core koncept (context-gathering engine +
LLM code-assist) OKTIMAS ke tools/ mein as native layer.

Credits: inspired by https://github.com/continuedev/continue (Apache-2.0).
No original code copied — clean-room pattern implementation.
Offline-safe: file-system context work without network; LLM calls graceful.
"""
from __future__ import annotations

import math
import os
from collections import Counter
from pathlib import Path
from typing import Dict, List

CODE_EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".json", ".yaml",
             ".yml", ".toml", ".html", ".css", ".go", ".rs", ".java", ".sh"}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv",
             ".old_stray_backup", "imported_from_desktop", ".pytest_cache"}
MAX_FILE_CHARS = 20000


def _score_tfidf(query_terms: List[str], text: str) -> float:
    """Ultra-lite TF-IDF-style relevance score (no sklearn needed)."""
    words = text.lower().split()
    if not words:
        return 0.0
    counts = Counter(words)
    score = 0.0
    for t in query_terms:
        tf = counts.get(t.lower(), 0)
        if tf:
            score += tf * math.log(1 + len(words) / (1 + tf))
    return score


def gather_context(root: str, query: str, max_files: int = 8,
                   max_chars_each: int = MAX_FILE_CHARS) -> Dict:
    """Scan workspace for files most relevant to `query` (continue-style).

    Returns dict with ranked files (path, score, snippet preview).
    Fully offline — pure filesystem + TF-IDF-lite scoring.
    """
    root_p = Path(root)
    if not root_p.exists():
        return {"ok": False, "error": "root not found", "files": []}

    terms = [w for w in query.lower().split() if len(w) > 2]
    ranked: List[Dict] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in CODE_EXTS:
                continue
            fp = os.path.join(dirpath, fn)
            try:
                if os.path.getsize(fp) > 200_000:
                    continue
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except OSError:
                continue
            score = _score_tfidf(terms, text)
            # filename boost
            if any(t in fn.lower() for t in terms):
                score += 5.0
            if score > 0:
                ranked.append({"path": fp, "score": round(score, 2),
                               "size": len(text)})
    ranked.sort(key=lambda x: -x["score"])
    top = ranked[:max_files]
    # attach snippet previews
    for item in top:
        try:
            with open(item["path"], "r", encoding="utf-8",
                      errors="ignore") as f:
                body = f.read(max_chars_each)
            item["preview"] = body[:1500]
        except OSError:
            item["preview"] = ""
    return {"ok": True, "query": query, "files": top,
            "total_matches": len(ranked)}


def code_answer(root: str, query: str) -> str:
    """continue-style: gather context, then ask LLM (universal_llm fallback).

    Graceful: never crashes; offline → returns ranked files only.
    """
    ctx = gather_context(root, query)
    if not ctx.get("ok"):
        return "❌ " + ctx.get("error", "context failed")
    files = ctx["files"]
    if not files:
        return "⚡ No matching files found for: " + query

    lines = ["⚡ Context (continue-engine, top %d files):" % len(files)]
    for it in files:
        rel = os.path.relpath(it["path"], root)
        lines.append("  • %s (score %.1f)" % (rel, it["score"]))

    # Try LLM enhancement via universal_llm if available (hard timeout 60s
    # so a slow provider never hangs the CLI).
    import threading
    result_box = {}

    def _llm_worker():
        try:
            from brain.universal_llm import call_llm
            prompt = ("Answer the developer question about this codebase.\n"
                      "Question: %s\n\nRelevant files:\n%s\n\nAnswer briefly."
                      % (query, "\n".join(
                          "- %s:\n%s" % (os.path.relpath(f["path"], root),
                                         f["preview"][:800])
                          for f in files[:4])))
            result_box["reply"] = call_llm(prompt)
        except Exception:
            pass

    t = threading.Thread(target=_llm_worker, daemon=True)
    t.start()
    t.join(timeout=60)
    reply = result_box.get("reply")
    if reply and isinstance(reply, str) and len(reply) > 10:
        lines.append("")
        lines.append(reply[:2000])
    else:
        lines.append("  (LLM unavailable/slow — context-only mode)")

    return "\n".join(lines)


def is_available() -> bool:
    """continue-integration is pure-python — always available."""
    return True


if __name__ == "__main__":
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    q = " ".join(sys.argv[2:]) or "main entry point"
    print(code_answer(root, q))
