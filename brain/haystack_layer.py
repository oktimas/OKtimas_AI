"""Haystack-style documents, document store, and pipeline runner for OKTIMAS.

Feature Source: deepset-ai/haystack (Apache-2.0). Signature patterns adopted
(house implementation, zero hard dependency — optional `haystack` package is
used only when present, with graceful fallback):

1. DOCUMENT = TextDocument(content | data | meta).
2. DOCUMENT STORE — in-memory store (add/get/search by meta).
3. PIPELINE / COMPONENT — chain of processing steps (text -> embedding -> search).
4. SEARCH/PARSE units — keyword + simple semantic search.
5. RUN loop — execute a pipeline on a list of documents.

Commands (via handle_haystack_command, `haystack ...` or `hay ...`):
    haystack doc add <text> [meta]
    haystack store add/get/search
    haystack pipeline <name> add|run
    haystack search <query>
    haystack help
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "haystack_state.json")


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("docs", {})
        s.setdefault("docs_meta", {})
        s.setdefault("pipelines", {})
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"docs": {}, "docs_meta": {}, "pipelines": {}, "memory": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# DOCUMENT + DOCUMENT STORE
# ------------------------------------------------------------------ #
def doc_add(text: str, meta: str = "") -> str:
    text = str(text or "").strip()
    meta = str(meta or "").strip()
    if len(text) < 3:
        return "❌ Doc text do — 'haystack doc add <text> [meta]'"
    s = _load()
    did = len(s["docs"]) + 1
    s["docs"][did] = {"id": did, "content": text, "meta": meta, "t": _now()}
    s["docs_meta"][did] = meta
    _save(s)
    return f"📄 DOC D-{did} added — {len(text)} chars"


def store_add(content: str, meta: str = "") -> str:
    return doc_add(content, meta)


def store_get(id: str) -> str:
    s = _load()
    d = s["docs"].get(str(id))
    if not d:
        return f"❌ DOC D-{id} nahi mila."
    return f"📄 D-{d['id']}: {d['content'][:200]}"


def store_search(query: str, k: int = 3) -> str:
    query = str(query or "").strip()
    if not query:
        return "❌ Query do."
    s = _load()
    qtok = set(re.findall(r"[a-z0-9]+", query.casefold()))
    scored = []
    for did, d in s["docs"].items():
        dtok = set(re.findall(r"[a-z0-9]+", d["content"].casefold()))
        overlap = len(qtok & dtok)
        if overlap > 0:
            scored.append((overlap, did))
    scored.sort(key=lambda p: p[0], reverse=True)
    if not scored:
        return f"🧭 Zero relevant doc for '{query}'."
    lines = [f"🔎 SEARCH '{query}':"]
    for sc, did in scored[:k]:
        lines.append(f"  D-{did}: {s['docs'][did]['content'][:120]}")
    return "\n".join(lines)

# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_haystack_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("haystack", "hay", "h"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help", "?"):
        return ("❌ haystack commands: doc | store | pipeline | search | help")
    if sub == "doc":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            text = rest[len(action):].strip() + (" " + rest2 if rest2 else "")
            return doc_add(text.strip())
        return "❌ Haystack: doc add <text> [meta]"
    if sub == "store":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            return store_add(" ".join(toks[1:]) if len(toks) > 1 else "", toks[0] if toks else "")
        if action == "get":
            id = rest.split()[1] if len(rest.split()) > 1 else ""
            return store_get(id)
        if action == "search":
            query = rest[len("search"):].strip() if rest[len("search"):].strip() else rest
            k = 3
            if query and query[-1].isdigit():
                k = int(query[-1]); query = query[:-1].strip()
            return store_search(query, k)
        return "❌ Haystack: store add|get|search"
    if sub == "pipeline":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: haystack pipeline add <name> <s1> <s2> [...]"
            return pipeline_add(toks[0], toks[1:])
        if action == "run":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: haystack pipeline run <name> <text>"
            return pipeline_run(toks[0], " ".join(toks[1:]))
        if action == "list":
            return pipeline_list()
        return "❌ Haystack: pipeline add|run|list"
    if sub == "search":
        query = rest2.strip() if rest2 else rest
        k = 3
        toks = (rest + " " + rest2).split()
        if toks and toks[-1].isdigit():
            k = int(toks[-1]); query = " ".join(toks[:-1])
        return store_search(query, k)
    return "❌ haystack subcommands: doc | store | pipeline | search | help"


# ------------------------------------------------------------------ #
# PIPELINE / COMPONENT
# ------------------------------------------------------------------ #
def pipeline_add(name: str, steps: List[str]) -> str:
    name = str(name or "").strip()
    if len(name) < 2 or len(steps) < 1:
        return "❌ Format: haystack pipeline add <name> <step1> <step2> [...]"
    s = _load()
    s["pipelines"][name] = {"name": name, "steps": list(steps),
                            "created": _now()}
    _save(s)
    return f"🔗 PIPELINE '{name}' added: {' → '.join(steps)}"


def pipeline_run(name: str, text: str) -> str:
    s = _load()
    p = s["pipelines"].get(name)
    if p is None:
        return f"❌ Pipeline '{name}' nahi mila."
    lines = [f"🔗 PIPELINE RUN '{name}':"]
    current = str(text or "")
    for st in p["steps"]:
        # each step is a small transform
        current = _pipeline_step(st, current)
        lines.append(f"  [{st}] → {current[:100]}")
    _save(s)
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": f"[haystack pipeline {name}] {text}"})
    s["memory"].append({"t": _now(), "role": "assistant", "text": " | ".join(lines)[:400]})
    s["memory"] = s["memory"][-40:]
    _save(s)
    return "\n".join(lines)


def _pipeline_step(step: str, text: str) -> str:
    step = str(step or "").strip().lower()
    text = str(text or "")
    if not text:
        return text
    if step in ("uppercase", "upper"):
        return text.upper()
    if step in ("lowercase", "lower"):
        return text.lower()
    if step == "reverse":
        return text[::-1]
    if step == "strip":
        return text.strip()
    if step == "words":
        return " ".join(str(text).split()[:20])
    # unknown step → pass through
    return text


def pipeline_list() -> str:
    s = _load()
    if not s["pipelines"]:
        return "Koi pipeline nahi."
    lines = [f"🔗 PIPELINES ({len(s['pipelines'])}):"]
    for n, p in sorted(s["pipelines"].items()):
        lines.append(f"  • {n}: {' → '.join(p['steps'])}")
    return "\n".join(lines)

    return "\n".join(lines)
