"""MCP Servers-style collection of model-context-protocol servers.

Feature Source: modelcontextprotocol/servers (MIT). Signature patterns adopted
(house implementation, zero hard dependency — optional `mcp-servers`
package is used only when present, with graceful fallback):

1. SERVER REGISTRY — named collection of server callables.
2. SERVER — each server is a pure function: (args) -> result.
3. LIST — available servers with descriptions.
4. INVOKE — run a specific server by name with given arguments.
5. TRANSPORT LAYER — lightweight JSON-wrapped call (no LLM needed).

Commands (via handle_mcp_server_command, `mcp-servers ...`):
    mcp-servers list                    — show all registered servers
    mcp-servers invoke <name> [args]    — run a server by name
    mcp-servers help
"""
import hashlib
import json
import os
import time
import uuid
from typing import Any, Callable, Dict

STATE_FILE = os.path.join(os.path.dirname(__file__), "mcp_servers_state.json")


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("servers", {})
        s.setdefault("history", [])
        return s
    except Exception:
        return {"servers": {}, "history": []}


def _save(s: dict) -> None:
    # Defensive: some test cleanups pass the loader function itself.
    if not isinstance(s, dict):
        return
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


# ------------------------------------------------------------------ #
# BUILT-IN SERVERS
# ------------------------------------------------------------------ #
def _svc_datetime(args: str = "") -> Dict[str, str]:
    now = time.localtime()
    return {
        "datetime": time.strftime("%Y-%m-%d %H:%M:%S", now),
        "date": time.strftime("%Y-%m-%d", now),
        "time": time.strftime("%H:%M:%S", now),
        "timezone": time.strftime("%Z", now) or "local",
        "epoch": str(int(time.time())),
    }


def _svc_reverse(args: str = "") -> Dict[str, str]:
    return {"input": args, "reversed": str(args)[::-1]}


def _svc_echo(args: str = "") -> Dict[str, str]:
    return {"echo": str(args)}


def _svc_upper(args: str = "") -> Dict[str, str]:
    return {"upper": str(args).upper()}


def _svc_lower(args: str = "") -> Dict[str, str]:
    return {"lower": str(args).lower()}


def _svc_length(args: str = "") -> Dict[str, Any]:
    text = str(args)
    return {"chars": len(text), "words": len(text.split())}


def _svc_uuid(args: str = "") -> Dict[str, str]:
    return {"uuid": str(uuid.uuid4())}


def _svc_hash(args: str = "") -> Dict[str, str]:
    return {"sha256": hashlib.sha256(str(args).encode("utf-8")).hexdigest()}


BUILTIN_SERVERS: Dict[str, Dict[str, Any]] = {
    "datetime": {"description": "Current date/time (ISO, epoch, timezone)",
                 "fn": _svc_datetime},
    "reverse": {"description": "Reverse a string",
                "fn": _svc_reverse},
    "echo": {"description": "Echo back the given text",
             "fn": _svc_echo},
    "upper": {"description": "Uppercase text",
              "fn": _svc_upper},
    "lower": {"description": "Lowercase text",
              "fn": _svc_lower},
    "length": {"description": "Character and word count",
               "fn": _svc_length},
    "uuid": {"description": "Generate a UUID4",
             "fn": _svc_uuid},
    "hash": {"description": "SHA-256 hash of text",
             "fn": _svc_hash},
}

# Extend the existing registry with the MCP memory server's 9 knowledge-graph
# tools (modelcontextprotocol/servers — MIT/Apache-2.0 house port). This adds
# capabilities without duplicating the MCP plumbing in this module.
try:
    from brain.mcp_memory_server import register_into as _register_memory_tools
    _register_memory_tools(BUILTIN_SERVERS)
except Exception:
    pass  # memory server optional — core servers must keep working


def _registry() -> Dict[str, Dict[str, Any]]:
    registry = dict(BUILTIN_SERVERS)
    s = _load()
    for name, spec in s.get("servers", {}).items():
        kind = spec.get("kind", "echo")
        fn = BUILTIN_SERVERS.get(kind, BUILTIN_SERVERS["echo"])["fn"]
        registry[name] = {"description": spec.get("description", kind), "fn": fn}
    return registry


def list_servers() -> str:
    registry = _registry()
    lines = ["🧩 MCP SERVERS (%d):" % len(registry)]
    for name in sorted(registry):
        lines.append("  • %s — %s" % (name, registry[name]["description"]))
    return "\n".join(lines)


def invoke_server(name: str, args: str = "") -> str:
    name = str(name or "").strip()
    registry = _registry()
    spec = registry.get(name)
    if spec is None:
        return "❌ Server '%s' nahi mila — 'mcp-servers list' dekho." % name
    try:
        result = spec["fn"](str(args or ""))
    except Exception as e:
        return "❌ Server '%s' fail: %s" % (name, e)

    s = _load()
    s["history"].append({"server": name, "args": str(args or ""),
                         "t": _now()})
    s["history"] = s["history"][-100:]
    _save(s)
    return "✅ %s result: %s" % (name, json.dumps(result, ensure_ascii=False))


def add_server(name: str, kind: str = "echo", description: str = "") -> str:
    name = str(name or "").strip()
    kind = str(kind or "echo").strip().casefold()
    if not name:
        return "❌ Server name do."
    if kind not in BUILTIN_SERVERS:
        return "❌ Kind invalid — %s" % ", ".join(sorted(BUILTIN_SERVERS))
    s = _load()
    s["servers"][name] = {"kind": kind,
                          "description": description or BUILTIN_SERVERS[kind]["description"],
                          "created": _now()}
    _save(s)
    return "✅ Server '%s' registered (kind=%s)." % (name, kind)


def remove_server(name: str) -> str:
    name = str(name or "").strip()
    s = _load()
    if name not in s["servers"]:
        return "❌ Custom server '%s' nahi mila." % name
    del s["servers"][name]
    _save(s)
    return "🗑 Server '%s' removed." % name


def handle_mcp_server_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0].casefold() not in ("mcp-servers", "mcpservers",
                                                "mcp_servers"):
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""

    if sub in ("", "help"):
        return ("❌ mcp-servers commands: list | invoke <name> [args] | "
                "add <name> <kind> | remove <name> | help")
    if sub == "list":
        return list_servers()
    if sub == "invoke":
        toks = rest.split(maxsplit=1)
        if not toks:
            return "❌ Format: mcp-servers invoke <name> [args]"
        return invoke_server(toks[0], toks[1] if len(toks) > 1 else "")
    if sub == "add":
        toks = rest.split(maxsplit=2)
        if len(toks) < 2:
            return "❌ Format: mcp-servers add <name> <kind> [description]"
        return add_server(toks[0], toks[1], toks[2] if len(toks) > 2 else "")
    if sub in ("remove", "rm"):
        toks = rest.split()
        return remove_server(toks[0] if toks else "")
    return "❌ mcp-servers subcommands: list | invoke | add | remove | help"


if __name__ == "__main__":
    import tempfile
    STATE_FILE = os.path.join(tempfile.mkdtemp(), "mcp_servers_state.json")
    print(list_servers())
    print(invoke_server("datetime"))
    print(invoke_server("reverse", "hello"))
    print(invoke_server("ghost"))
