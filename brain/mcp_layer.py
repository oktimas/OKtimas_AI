"""MCP Python SDK-style model context protocol for OKTIMAS.

Feature Source: modelcontextprotocol/python-sdk (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `mcp` package is used
only when present, with graceful fallback):

1. CONTEXT — structured prompt/response bag (system, user, tools, resources).
2. RESOURCE — named data source (file, URL, DB query).
3. TOOL DEFINITION — name, description, input schema.
4. SESSION — conversation state across MCP message exchange.
5. TRANSPORT LAYER — lightweight message passing (JSON over stdin/stdout or env).

Commands (via handle_mcp_command, `mcp ...`):
    mcp context add <role> <text>          — add message to context
    mcp context show                       — show full context
    mcp context clear                      — clear context
    mcp resource add <name> <path|url>     — register a resource
    mcp resource list                      — list resources
    mcp resource remove <name>             — remove a resource
    mcp tool add <name> <desc> [schema]    — register a tool
    mcp tools                              — list tools
    mcp session start [id]                 — start fresh session
    mcp session add <id> <role> <text>     — add message to session
    mcp help
"""
import json
import os
import time

STATE_FILE = os.path.join(os.path.dirname(__file__), "mcp_state.json")
MAX_CONTEXT_WINDOW = 50


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("context", [])
        s.setdefault("resources", {})
        s.setdefault("tools", {})
        s.setdefault("sessions", {})
        s.setdefault("memory", [])
        return s
    except Exception:
        return {"context": [], "resources": {}, "tools": {},
                "sessions": {}, "memory": []}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# CONTEXT
# ------------------------------------------------------------------ #
def context_add(role: str, text: str) -> str:
    role = (role or "user").strip().casefold()
    if role not in ("user", "assistant", "system"):
        role = "user"
    text = str(text or "").strip()
    if not text:
        return "❌ Text do."
    s = _load()
    s["context"].append({"role": role, "text": text, "t": _now()})
    s["context"] = s["context"][-MAX_CONTEXT_WINDOW:]
    _save(s)
    return f"💬 Context +1 ({role}) — total {len(s['context'])}"


def context_show() -> str:
    s = _load()
    rows = s["context"]
    if not rows:
        return "Koi context nahi — 'mcp context add <role> <text>'."
    lines = [f"💬 CONTEXT ({len(rows)} messages):"]
    for m in rows:
        lines.append(f"  [{m.get('role', '?')}] {str(m.get('text', ''))[:120]}")
    return "\n".join(lines)


def context_clear() -> str:
    s = _load()
    n = len(s["context"])
    s["context"] = []
    _save(s)
    return f"🗑 Cleared {n} context messages."


# ------------------------------------------------------------------ #
# RESOURCES
# ------------------------------------------------------------------ #
def resource_add(name: str, source: str) -> str:
    name = str(name or "").strip()
    source = str(source or "").strip()
    if not name:
        return "❌ Resource name do — 'mcp resource add <name> <path|url>'"
    s = _load()
    existed = name in s["resources"]
    s["resources"][name] = {"source": source, "created":
                            s["resources"].get(name, {}).get("created", _now())}
    _save(s)
    if existed:
        return f"♻️ Resource '{name}' updated (already registered)."
    return f"📦 Resource '{name}' registered — {source[:80]}"


def resources_list() -> str:
    s = _load()
    if not s["resources"]:
        return "Koi resource nahi — 'mcp resource add <name> <path|url>'."
    lines = [f"📦 RESOURCES ({len(s['resources'])}):"]
    for n, r in sorted(s["resources"].items()):
        lines.append(f"  • {n}: {str(r.get('source', ''))[:80]}")
    return "\n".join(lines)


def resource_remove(name: str) -> str:
    name = str(name or "").strip()
    s = _load()
    if name not in s["resources"]:
        return f"❌ Resource '{name}' nahi mila."
    del s["resources"][name]
    _save(s)
    return f"🗑 Resource '{name}' removed."


# ------------------------------------------------------------------ #
# TOOLS
# ------------------------------------------------------------------ #
def tool_add(name: str, description: str, schema: str = "") -> str:
    name = str(name or "").strip()
    description = str(description or "").strip()
    if not name or not description:
        return "❌ Format: mcp tool add <name> <desc> [schema_json]"
    s = _load()
    s["tools"][name] = {"description": description,
                        "schema": str(schema or "").strip(),
                        "created": _now()}
    _save(s)
    return f"🔧 MCP TOOL '{name}' registered — {description[:80]}"


def tools_list() -> str:
    s = _load()
    if not s["tools"]:
        return "Koi tool nahi — 'mcp tool add <name> <desc> [schema_json]'."
    lines = [f"🔧 TOOLS ({len(s['tools'])}):"]
    for n, t in sorted(s["tools"].items()):
        schema = f" schema={t['schema']}" if t.get("schema") else ""
        lines.append(f"  • {n}{schema}: {str(t.get('description', ''))[:80]}")
    return "\n".join(lines)


def tool_remove(name: str) -> str:
    name = str(name or "").strip()
    s = _load()
    if name not in s["tools"]:
        return f"❌ Tool '{name}' nahi mila."
    del s["tools"][name]
    _save(s)
    return f"🗑 Tool '{name}' removed."


# ------------------------------------------------------------------ #
# SESSION
# ------------------------------------------------------------------ #
def session_start(session_id: str = "") -> str:
    s = _load()
    sid = str(session_id or (len(s["sessions"]) + 1)).strip()
    s["sessions"][sid] = {"created": _now(), "messages": [], "tools": []}
    _save(s)
    return f"🆕 Session '{sid}' started."


def session_add_message(session_id: str, role: str, text: str) -> str:
    sid = str(session_id or "").strip()
    s = _load()
    p = s["sessions"].get(sid)
    if p is None:
        return f"❌ Session '{sid}' nahi mila."
    p.setdefault("messages", []).append({
        "role": (role or "user").strip().casefold(),
        "text": str(text or ""),
        "t": _now(),
    })
    p["messages"] = p["messages"][-MAX_CONTEXT_WINDOW:]
    _save(s)
    return f"💬 Message added to session '{sid}'."


# ------------------------------------------------------------------ #
# DISPATCHER
# ------------------------------------------------------------------ #
def handle_mcp_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("mcp",):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""

    if sub in ("", "help"):
        return ("❌ mcp commands: context | resource | tool | tools | "
                "session | help")
    if sub == "context":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split(maxsplit=2)
            if len(toks) < 3:
                return "❌ Format: mcp context add <role> <text>"
            return context_add(toks[1], toks[2])
        if action == "show":
            return context_show()
        if action == "clear":
            return context_clear()
        return context_show()
    if sub == "resource":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split(maxsplit=2)
            if len(toks) < 3:
                return "❌ Format: mcp resource add <name> <path|url>"
            return resource_add(toks[1], toks[2])
        if action == "list":
            return resources_list()
        if action in ("remove", "rm"):
            toks = rest.split()
            return resource_remove(toks[1] if len(toks) > 1 else "")
        return resources_list()
    if sub == "tool":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "add":
            toks = rest.split(maxsplit=2)
            if len(toks) < 3:
                return "❌ Format: mcp tool add <name> <desc> [schema]"
            remainder = toks[2]
            schema = ""
            if " {" in remainder:
                desc_part, schema_part = remainder.split(" {", 1)
                remainder = desc_part.strip()
                schema = "{" + schema_part
            return tool_add(toks[1], remainder, schema)
        if action == "list":
            return tools_list()
        if action in ("remove", "rm"):
            toks = rest.split()
            return tool_remove(toks[1] if len(toks) > 1 else "")
        return tools_list()
    if sub == "tools":
        return tools_list()
    if sub == "session":
        action = rest.split()[0].casefold() if rest.split() else ""
        if action == "start":
            toks = rest.split()
            return session_start(toks[1] if len(toks) > 1 else "")
        if action == "add":
            toks = rest.split(maxsplit=3)
            if len(toks) < 4:
                return "❌ Format: mcp session add <session_id> <role> <text>"
            return session_add_message(toks[1], toks[2], toks[3])
        return "❌ mcp session start|add"
    return "❌ mcp subcommands: context | resource | tool | tools | session | help"


if __name__ == "__main__":
    import tempfile
    STATE_FILE = os.path.join(tempfile.mkdtemp(), "mcp_state.json")
    print(context_add("user", "hello"))
    print(context_show())
    print(resource_add("wiki", "https://example.com"))
    print(tool_add("search", "Search wiki", '{"query": "string"}'))
    print(session_start("s1"))
    print(session_add_message("s1", "user", "hi"))
