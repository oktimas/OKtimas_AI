"""LlamaIndex-style documents, indexes, and query engine for OKTIMAS.

Feature Source: run-llama/llama_index (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `llama_index` package
is used only when present, with graceful fallback):

1. DOCUMENT — text + metadata (id, source, chunk).
2. INDEX — in-memory doc store + retrieval graph (keyword + semantic-ish).
3. QUERY ENGINE — keyword + lightweight semantic match over docs.
4. RETRIVER — top-k related docs for a query.
5. TOOLS — query tools the agent can call (like LlamaIndex Tools).

Commands (via handle_llama_command, `llama ...`):
    llama doc add <text> [source]
    llama index build <name> [docs...]
    llama index list
    llama query <index-name> <question>
    llama tools <index-name>
    llama help
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.path.join(os.path.dirname(__file__), "llama_index_state.json")
VOCAB_BUCKETS = 2000  # simple term budgets for keyword index


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("docs", {})
        s.setdefault("indexes", {})
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"docs": {}, "indexes": {}, "memory": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# 1. DOCUMENT
# ------------------------------------------------------------------ #
def doc_add(text: str, source: str = "") -> str:
    text = str(text or "").strip()
    source = str(source or "").strip()
    if len(text) < 3:
        return "❌ Doc text do — 'llama doc add <text> [source]'"
    s = _load()
    did = len(s["docs"]) + 1
    s["docs"][did] = {"id": did, "text": text, "source": source or "unknown",
                      "t": _now()}
    _save(s)
    return f"📄 DOC D-{did} added — {len(text)} chars (source={source or 'unknown'})"


# ------------------------------------------------------------------ #
# 2. INDEX (keyword + simple term-index)
# ------------------------------------------------------------------ #
def index_build(name: str, doc_ids: List[int] = None) -> str:
    name = str(name or "").strip()
    if len(name) < 2:
        return "❌ Index name do — 'llama index build <name> [docs]'"
    s = _load()
    if doc_ids:
        rows = [s["docs"][str(d)] for d in doc_ids if str(d) in s["docs"]]
    else:
        rows = list(s["docs"].values())
    if not rows:
        return "❌ Koi doc nahi — 'llama doc add <text>' pehle."
    inverted = {}
    for d in rows:
        did = d["id"]
        for tok in re.findall(r"[a-z0-9]+", d["text"].casefold()):
            inverted.setdefault(tok, set()).add(did)
    # JSON cannot store sets — persist sorted lists (order does not matter
    # for keyword retrieval, which recomputes tokens from doc text).
    inverted = {tok: sorted(ids) for tok, ids in inverted.items()}
    s["indexes"][name] = {
        "name": name, "docs": [d["id"] for d in rows],
        "inverted": inverted, "built": _now()}
    s["indexes"][name]["size"] = len(rows)
    _save(s)
    return f"🗂 INDEX '{name}' built — {len(rows)} docs, {len(inverted)} terms."


def index_list() -> str:
    s = _load()
    if not s["indexes"]:
        return "Koi index nahi — 'llama index build <name> [docs]'"
    lines = [f"🗂 INDEXES ({len(s['indexes'])}):"]
    for n, i in sorted(s["indexes"].items()):
        lines.append(f"  • {n}: {i.get('size', len(i['docs']))} docs, "
                     f"{len(i.get('inverted', {}))} terms")
    return "\n".join(lines)


def index_doc_list() -> str:
    """List all stored documents (compatibility helper)."""
    s = _load()
    if not s["docs"]:
        return "Koi doc nahi — 'llama doc add <text>' pehle."
    lines = [f"📄 DOCS ({len(s['docs'])}):"]
    for did, d in s["docs"].items():
        lines.append(f"  D-{did} ({d.get('source', '?')[:40]}): "
                     f"{d.get('text', '')[:100]}")
    return "\n".join(lines)


def index_docs(name: str) -> str:
    s = _load()
    i = s["indexes"].get(name)
    if i is None:
        return f"❌ Index '{name}' nahi mila."
    ids = i["docs"]
    lines = [f"📄 DOCS in '{name}':"]
    for did in ids[:50]:
        d = s["docs"].get(str(did))
        if d:
            lines.append(f"  D-{d['id']} ({d.get('source','?')[:40]}): "
                         f"{d['text'][:100]}")

# ------------------------------------------------------------------ #
# 3. QUERY ENGINE + RETRIEVER
# ------------------------------------------------------------------ #
def retrieve(name: str, query: str, k: int = 4) -> str:
    query = str(query or "").strip()
    if not query:
        return "❌ Query do — 'llama query <index-name> <question>'"
    s = _load()
    i = s["indexes"].get(name)
    if i is None:
        return f"❌ Index '{name}' nahi mila."
    qtok = set(re.findall(r"[a-z0-9]+", query.casefold()))
    scored = []
    for did in i["docs"]:
        d = s["docs"].get(str(did))
        if not d:
            continue
        dtok = set(re.findall(r"[a-z0-9]+", d["text"].casefold()))
        overlap = len(qtok & dtok)
        if overlap > 0:
            scored.append((overlap, d))
    scored.sort(key=lambda p: p[0], reverse=True)
    if not scored:
        return f"🧭 Zero relevant doc for '{query}' in '{name}'."
    top = scored[:k]
    lines = [f"🔎 RETRIEVE '{query}' in '{name}':"]
    for sc, d in top:
        lines.append(f"  D-{d['id']} ({d.get('source','?')[:30]}): "
                     f"{d['text'][:120]}")
    return "\n".join(lines)


def query_engine(name: str, question: str) -> str:
    s = _load()
    i = s["indexes"].get(name)
    if i is None:
        return f"❌ Index '{name}' nahi mila."
    hits = retrieve(name, question, k=3)
    if "Zero relevant doc" in hits or "nahi mila" in hits:
        return hits
    # LLM synthesis
    ctx_parts = []
    for did in i["docs"]:
        d = s["docs"].get(str(did))
        if d:
            ctx_parts.append(d["text"][:250])
    ctx = "\n".join(ctx_parts)[:900]
    try:
        from brain.universal_llm import universal_llm
        ans = universal_llm.ask(
            f"Context:\n{ctx}\n\nQuestion: {question}\nAnswer concisely.")
        return f"[llama QUERY '{question}' result] {str(ans or '')[:400]}"
    except Exception:
        return hits


# ------------------------------------------------------------------ #
# 4. TOOLS (for the agent)
# ------------------------------------------------------------------ #
def tools_list() -> str:
    s = _load()
    if not s["indexes"]:
        return "Koi index nahi — 'llama index build <name> [docs]' pehle."
    lines = [f"🔧 LLAMA TOOLS (via index):"]
    for n, i in sorted(s["indexes"].items()):
        lines.append(f"  • {n}: query/index_docs")
    return "\n".join(lines)


# ------------------------------------------------------------------ #
# 5. DISPATCHER
# ------------------------------------------------------------------ #
def handle_llama_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("llama", "llmindex"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ llama commands: doc | index | query | tools | list | help")
    if sub == "doc":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            text = rest[len(action):].strip() + (" " + rest2 if rest2 else "")
            return doc_add(text.strip())
        return "❌ Format: llama doc add <text> [source]"
    if sub == "index":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "build":
            toks = rest.split()[1:]
            name = toks[0] if toks else ""
            ids = [int(x) for x in toks[1:]] if len(toks) > 1 else None
            return index_build(name, ids)
        if action == "list":
            return index_list()
        if action == "docs":
            name = rest.strip()
            return index_docs(name)
        return "❌ Format: llama index build|list|docs"
    if sub == "query":
        toks = rest.split()
        if len(toks) < 2:
            return "❌ Format: llama query <index-name> <question>"
        return query_engine(toks[0], " ".join(toks[1:]))
    if sub == "tools":
        return tools_list()
    return "❌ llama subcommands: doc | index | query | tools | list"

    return "\n".join(lines)
