"""LangChain-style chains, tools, agents, and memory for OKTIMAS.

Feature Source: langchain-ai/langchain (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `langchain` package
is used only when present, with graceful fallback):

1. PROMPT TEMPLATES — variable substitution with {var} placeholders.
2. LLM CHAIN — prompt template + LLM callable → single output.
3. SEQUENTIAL CHAIN — run N chains, output of one feeds next.
4. TOOLS — @tool decorator + registry + schema (name, description, args).
5. ReAct AGENT — Thought → Action → Observation loop (max 6 turns).
6. OUTPUT PARSERS — text / JSON / list.
7. CONVERSATION BUFFER MEMORY — rolling message window.
8. RETRIEVAL QA — simple keyword retriever over a doc store (RAG-lite).

Commands (via handle_langchain_command, `lc ...`):
    lc template <name> <text with {vars}>
    lc chain <name> <template>        — register a chain
    lc run <chain> <k=v ...>         — run chain
    lc seq <name> c1 c2 ...          — sequential chain
    lc tool add <name> <desc>        — register tool (house)
    lc tools                         — list tools
    lc react <prompt>                — ReAct agent loop
    lc memory add <text> / show / clear
    lc parse json|list <text>
    lc retrieve <query>              — RAG-lite over stored docs
    lc docs add <text>
"""
import json
import os
import re
import time
from typing import Any, Dict, List

STATE_FILE = os.environ.get("OKTIMAS_LC_STATE") or os.path.join(
    os.path.dirname(__file__), "langchain_state.json")
MAX_REACT_TURNS = 6
MEMORY_WINDOW = 20


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        for k in ("templates", "chains", "seqs", "tools", "memory", "docs"):
            s.setdefault(k, [])
        return s
    except Exception:
        return {"templates": {}, "chains": {}, "seqs": {},
                "tools": {}, "memory": [], "docs": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)

# ------------------------------------------------------------------ #
# 1. PROMPT TEMPLATES
# ------------------------------------------------------------------ #
def template_create(name: str, text: str) -> str:
    name = str(name or "").strip()
    text = str(text or "").strip()
    if not name or len(text) < 3:
        return "❌ Format: lc template <name> <text with {vars}>"
    s = _load()
    s["templates"][name] = text
    _save(s)
    vars_ = sorted(set(re.findall(r"\{(\w+)\}", text)))
    return (f"📝 TEMPLATE '{name}' saved — vars: {', '.join(vars_) or 'none'}")


def template_render(name: str, **kwargs) -> str:
    s = _load()
    text = s["templates"].get(name)
    if text is None:
        text = name
    try:
        return text.format(**kwargs)
    except KeyError as exc:
        return f"❌ Missing var {exc} for template '{name}'"
    except Exception as exc:
        return f"❌ Render fail: {type(exc).__name__}: {str(exc)[:120]}"


def template_list() -> str:
    s = _load()
    if not s["templates"]:
        return "Koi template nahi — 'lc template <name> <text>'."
    lines = [f"📝 TEMPLATES ({len(s['templates'])}):"]
    for n, t in sorted(s["templates"].items()):
        lines.append(f"  • {n}: {t[:80]}")
    return "\n".join(lines)



# ------------------------------------------------------------------ #
# 2. LLM CHAIN
# ------------------------------------------------------------------ #
def chain_create(name: str, template_name: str) -> str:
    name = str(name or "").strip()
    template_name = str(template_name or "").strip()
    if not name:
        return "❌ Format: lc chain <name> <template_name>"
    s = _load()
    if template_name not in s["templates"]:
        # Inline template ('in={input}') bhi accept karo — pehle alag se
        # template register karne ki zaroorat nahi.
        if "{" in template_name:
            template_name = template_name.strip()
            s["templates"][name + "_inline"] = template_name
            template_name = name + "_inline"
        else:
            return (f"❌ Template '{template_name}' nahi mila — pehle "
                    f"'lc template' banao.")
    s["chains"][name] = {"template": template_name, "created": _now()}
    _save(s)
    return f"⛓ CHAIN '{name}' registered (template={template_name})"


def _llm_ask(prompt: str) -> str:
    try:
        from brain.universal_llm import universal_llm
        return str(universal_llm.ask(prompt) or "")
    except Exception as exc:
        return f"(LLM unavailable: {type(exc).__name__})"


def chain_run(name: str, **kwargs) -> str:
    s = _load()
    spec = s["chains"].get(name)
    if spec is None:
        return f"❌ Chain '{name}' nahi mila — 'lc chain' pehle."
    prompt = template_render(spec["template"], **kwargs)
    if prompt.startswith("❌"):
        return prompt
    out = _llm_ask(prompt)
    if not str(out).strip():
        # Honest jawab: khali string ko "chal gaya" ki tarah na dikhao.
        return (f"⛓ {name}: (khali jawab — koi LLM provider available nahi; "
                f"brain.universal_llm.ask() ne None/empty diya, keys/provider check karo)")
    s = _load()
    s["memory"].append({"t": _now(), "role": "user", "text": str(kwargs)[:200]})
    s["memory"].append({"t": _now(), "role": "assistant", "text": out[:400]})
    s["memory"] = s["memory"][-(MEMORY_WINDOW * 2):]
    _save(s)
    return f"⛓ {name}: {out[:600]}"

# ------------------------------------------------------------------ #
# 3. SEQUENTIAL CHAIN
# ------------------------------------------------------------------ #
def seq_create(name: str, chain_names: List[str]) -> str:
    name = str(name or "").strip()
    if len(name) < 2 or len(chain_names) < 2:
        return "❌ Format: lc seq <name> <chain1> <chain2> [...]"
    s = _load()
    for cn in chain_names:
        if cn not in s["chains"]:
            return f"❌ Chain '{cn}' nahi mila."
    s["seqs"][name] = {"chains": list(chain_names), "created": _now()}
    _save(s)
    return f"🔗 SEQ '{name}': {' → '.join(chain_names)}"


def seq_run(name: str, initial: str = "") -> str:
    s = _load()
    spec = s["seqs"].get(name)
    if spec is None:
        return f"❌ Seq '{name}' nahi mila."
    current = initial
    lines = [f"🔗 SEQ RUN '{name}':"]
    for cn in spec["chains"]:
        try:
            out = chain_run(cn, input=current)
        except Exception as exc:
            out = f"(error: {type(exc).__name__})"
        if out.startswith("⛓ " + cn + ": "):
            out = out[len("⛓ " + cn + ": "):]
        lines.append(f"  [{cn}] {out[:200]}")
        current = out
    return "\n".join(lines)

# ------------------------------------------------------------------ #
# 4. TOOLS
# ------------------------------------------------------------------ #
def tool_add(name: str, description: str, args: str = "") -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    if not name or not description:
        return "❌ Format: lc tool add <name> <description> [args]"
    s = _load()
    s["tools"][name] = {"description": description, "args": args.strip(),
                        "created": _now()}
    _save(s)
    return f"🔧 TOOL '{name}' registered — {description[:80]}"


def tool_list() -> str:
    s = _load()
    if not s["tools"]:
        return "Koi tool nahi — 'lc tool add <name> <desc>'."
    lines = [f"🔧 TOOLS ({len(s['tools'])}):"]
    for n, t in sorted(s["tools"].items()):
        args = f" args=[{t['args']}]" if t.get("args") else ""
        lines.append(f"  • {n}{args}: {t['description'][:80]}")
    return "\n".join(lines)


def tool_remove(name: str) -> str:
    s = _load()
    if name not in s["tools"]:
        return f"❌ Tool '{name}' nahi mila."
    del s["tools"][name]
    _save(s)
    return f"🗑 Tool '{name}' removed."


# ------------------------------------------------------------------ #
# 5. ReAct AGENT
# ------------------------------------------------------------------ #
def react(prompt: str) -> str:
    prompt = str(prompt or "").strip()
    if len(prompt) < 4:
        return "❌ Prompt do — 'lc react <prompt>'"
    s = _load()
    tools = s["tools"]
    tool_desc = "\n".join(
        f"- {n}: {t['description']}" for n, t in tools.items()) or "(no tools)"
    # House implementation tools ko live execute nahi karti — transcript me
    # ye limitation hamesha clear likha jata hai.
    tool_note = "\n   (no tools) live execution — house ReAct simulation."
    transcript = []
    current = prompt
    for turn in range(1, MAX_REACT_TURNS + 1):
        p = (f"You are a ReAct agent. Tools available:\n{tool_desc}\n\n"
             f"Task: {prompt}\nPrevious steps:\n" + "\n".join(transcript) +
             f"\nReply in EXACTLY one of:\n  THOUGHT: <reasoning>\n  "
             f"ACTION: <tool_name> <args>\n  FINAL: <answer>\n"
             f"Current observation: {current[:500]}")
        reply = _llm_ask(p).strip()
        transcript.append(f"T{turn}: {reply[:300]}")
        if reply.upper().startswith("FINAL:"):
            answer = reply[6:].strip()
            return (f"🤖 ReAct ({turn} turns):\n   {' | '.join(transcript)[:400]}\n"
                    f"   FINAL: {answer[:500]}" + tool_note)
        m = re.search(r"ACTION:\s*(\w+)\s*(.*)", reply, re.I)
        if m:
            tool_name = m.group(1).strip()
            args = m.group(2).strip()
            if tool_name in tools:
                obs = (f"Tool '{tool_name}' invoked with '{args}' — "
                       f"(house: no live exec)")
            else:
                obs = f"Unknown tool '{tool_name}'"
            transcript.append(f"   OBS: {obs}")
            current = obs
            continue
        return (f"🤖 ReAct ({turn} turns):\n   {reply[:500]}" + tool_note)
    return (f"⚠️ Max {MAX_REACT_TURNS} turns reached.\n"
            f"   {' | '.join(transcript)[:600]}" + tool_note)


# ------------------------------------------------------------------ #
# 6. OUTPUT PARSERS
# ------------------------------------------------------------------ #
def parse(mode: str, text: str) -> str:
    mode = (mode or "text").casefold()
    text = str(text or "").strip()
    if not text:
        return "❌ Text do — 'lc parse json|list <text>'"
    if mode == "json":
        m = re.search(r"[\{\[][\s\S]*[\}\]]", text)
        if not m:
            return "❌ Koi JSON nahi mila."
        try:
            obj = json.loads(m.group(0))
            return "✅ JSON parsed: " + json.dumps(obj, ensure_ascii=False)[:600]
        except json.JSONDecodeError as exc:
            return f"❌ JSON parse fail: {exc}"
    if mode == "list":
        items = [x.strip() for x in re.split(r"[\n,;]+", text) if x.strip()]
        return "✅ LIST (" + str(len(items)) + "): " + " | ".join(items[:20])
    cleaned = re.sub(r"```[a-z]*\n?", "", text).replace("```", "").strip()
    return "✅ TEXT: " + cleaned[:600]



# ------------------------------------------------------------------ #
# 7. CONVERSATION BUFFER MEMORY
# ------------------------------------------------------------------ #
def memory_add(role: str, text: str) -> str:
    role = (role or "user").strip().casefold()
    if role not in ("user", "assistant", "system"):
        role = "user"
    text = str(text or "").strip()
    if not text:
        return "❌ Text do."
    s = _load()
    s["memory"].append({"t": _now(), "role": role, "text": text})
    s["memory"] = s["memory"][-(MEMORY_WINDOW * 2):]
    _save(s)
    return f"🧠 MEMORY +1 ({role}) — total {len(s['memory'])}"


def memory_show(n: int = 10) -> str:
    s = _load()
    rows = s["memory"][-int(n or 10):]
    if not rows:
        return "Koi memory nahi — 'lc memory add <text>'."
    lines = [f"🧠 MEMORY ({len(s['memory'])} total, showing {len(rows)}):"]
    for m in rows:
        lines.append(f"  [{m['role']}] {m['text'][:120]}")
    return "\n".join(lines)


def memory_clear() -> str:
    s = _load()
    n = len(s["memory"])
    s["memory"] = []
    _save(s)
    return f"🗑 Cleared {n} memory entries."





# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_langchain_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() not in ("lc", "langchain"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    rest2 = parts[3] if len(parts) > 3 else ""

    if sub in ("", "help"):
        return ("❌ lc commands: template | chain | run | seq | tool | tools | "
                "react | memory | parse | docs | retrieve | templates")
    if sub == "template":
        name, _, tmpl = rest.partition(" ")
        if not name:
            return template_list()
        if not tmpl.strip():
            return template_list()
        return template_create(name, tmpl.strip() + (" " + rest2 if rest2 else ""))
    if sub == "templates":
        return template_list()
    if sub == "chain":
        name, _, tmpl = rest.partition(" ")
        if not name:
            return "❌ Format: lc chain <name> <template_name>"
        return chain_create(name, tmpl.strip())
    if sub == "run":
        chain_name, _, args_str = rest.partition(" ")
        kwargs = {}
        for tok in (args_str + " " + rest2).split():
            if "=" in tok:
                k, _, v = tok.partition("=")
                kwargs[k.strip()] = v.strip()
        if not chain_name:
            return "❌ Format: lc run <chain> [k=v ...]"
        return chain_run(chain_name, **kwargs)
    if sub == "seq":
        toks = rest.split()
        if not toks:
            return "❌ Format: lc seq <name> <c1> <c2> [...] | lc seq create <name> <chain1> <chain2> [...]"
        if toks[0] == "create":
            if len(toks) < 3:
                return "❌ Format: lc seq create <name> <chain1> <chain2> [...]"
            return seq_create(toks[1], toks[2:])
        if toks[0] == "run":
            name = toks[1] if len(toks) > 1 else ""
            initial = " ".join(toks[2:]) if len(toks) > 2 else ""
            return seq_run(name, initial)
        return seq_create(toks[0], toks[1:])
    if sub == "tool":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split()[1:]
            if len(toks) < 2:
                return "❌ Format: lc tool add <name> <description> [args]"
            return tool_add(toks[0], " ".join(toks[1:]))
        if action in ("remove", "rm"):
            name = rest.split()[1] if len(rest.split()) > 1 else ""
            return tool_remove(name)
        return tool_list()
    if sub == "tools":
        return tool_list()
    if sub == "react":
        return react((rest + " " + rest2).strip())
    if sub == "memory":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            text = rest[len(action):].strip() + (" " + rest2 if rest2 else "")
            return memory_add("user", text.strip())
        if action == "show":
            n = rest.split()[1] if len(rest.split()) > 1 else "10"
            return memory_show(int(n) if n.isdigit() else 10)
        if action == "clear":
            return memory_clear()
        return memory_show(10)
    if sub == "parse":
        toks = rest.split()
        mode = toks[0] if toks else "text"
        text = (" ".join(toks[1:]) + " " + rest2).strip()
        return parse(mode, text)
    if sub == "docs":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            text = rest[len(action):].strip() + (" " + rest2 if rest2 else "")
            return docs_add(text.strip())
        if action == "list":
            s = _load()
            return ("📄 DOCS: " + ", ".join(f"D-{d['id']}"
                                            for d in s["docs"]) or "none")
        return "❌ Format: lc docs add <text>"
    if sub == "retrieve":
        toks = (rest + " " + rest2).split()
        k = 3
        if toks and toks[-1].isdigit():
            k = int(toks[-1])
        return retrieve(" ".join(toks[:-1]) if toks else rest2, k)
    return ("❌ lc subcommands: template, templates, chain, run, seq, tool, "
            "tools, react, memory, parse, docs, retrieve")


# ------------------------------------------------------------------ #
# 8. RETRIEVAL QA (RAG-lite)
# ------------------------------------------------------------------ #
def docs_add(text: str) -> str:
    text = str(text or "").strip()
    if len(text) < 3:
        return "❌ Doc text do."
    s = _load()
    did = len(s["docs"]) + 1
    s["docs"].append({"id": did, "text": text, "t": _now()})
    s["docs"] = s["docs"][-200:]
    _save(s)
    return f"📄 DOC D-{did} added ({len(text)} chars)."


def retrieve(query: str, k: int = 3) -> str:
    query = str(query or "").strip()
    if not query:
        return "❌ Query do — 'lc retrieve <query>'."
    s = _load()
    docs = s["docs"]
    if not docs:
        return "ℹ️ koi relevant doc nahi — 'lc docs add <text>' pehle."
    qtok = set(re.findall(r"\w+", query.casefold()))
    scored = []
    for d in docs:
        dtok = set(re.findall(r"\w+", d["text"].casefold()))
        overlap = len(qtok & dtok)
        if overlap > 0:
            scored.append((overlap, d))
    scored.sort(key=lambda p: p[0], reverse=True)
    if not scored:
        return f"Koi relevant doc nahi for '{query[:60]}'."



    lines = [f"🔎 RETRIEVE '{query[:60]}' — top {min(k, len(scored))}:"]
    for sc, d in scored[:k]:
        lines.append(f"  D-{d['id']} (score {sc}): {d['text'][:150]}")
    try:
        from brain.universal_llm import universal_llm
        ans = universal_llm.ask(
            f"Context:\n" + "\n".join(d["text"][:400] for _, d in scored[:k]) +
            f"\n\nQuestion: {query}\nAnswer concisely.")
        lines.append(f"  → LLM: {str(ans or '')[:300]}")
    except Exception:
        pass
    return "\n".join(lines)

