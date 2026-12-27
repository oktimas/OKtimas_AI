"""
OKTIMAS MCP CLIENT v1.0 — Constitution blueprint line 39:
  "MCP-compatible integrations for connecting tools and data sources."

REAL MCP protocol implementation (JSON-RPC 2.0 over stdio):
  1. initialize handshake (protocolVersion + capabilities)
  2. notifications/initialized
  3. tools/list — server ke tools + schemas
  4. tools/call — tool chalao, content wapas

SAFETY (blueprint line 85 — MCP guidance):
  - Koi server AUTO-CONNECT nahi hota — Hassan khud 'mcp add' kare
  - Server results = UNTRUSTED data (prompt-injection defense)
  - Har call par timeout; process zomboni nahi hota
  - 'mcp call' se pehle tools/list se schema dikhta hai

Commands:
  mcp add <name> <command...>    — server register karo
  mcp list                       — registered servers
  mcp remove <name>              — server hatao
  mcp tools <name>               — connect karke tools list
  mcp call <name> <tool> {json}  — tool call karo
  mcp status                     — overview
"""
import json
import os
import subprocess
import threading


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)


_VERSION = "1.0"
_PROTOCOL = "2024-11-05"
_FILE = os.path.join(os.path.dirname(__file__), "mcp_servers.json")
_TIMEOUT = 30


def _load():
    try:
        with open(_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception as _e:
        return {}


def _save(d):
    try:
        with open(_FILE, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
    except Exception as _e:
        _sf_log(__file__, 0, _e)


class MCPClient:
    """Ek MCP server se baat karne wala client — stdio JSON-RPC 2.0."""

    def __init__(self, command, name="mcp"):
        self.name = name
        self.command = command
        self.proc = None
        self._id = 0
        self._buf = ""
        self._lock = threading.Lock()
        self.last_error = ""
        self.server_info = {}

    def _send(self, obj):
        line = json.dumps(obj, ensure_ascii=False) + "\n"
        self.proc.stdin.write(line)
        self.proc.stdin.flush()

    def _next_id(self):
        self._id += 1
        return self._id

    def _read_msg(self, timeout=_TIMEOUT):
        """Line-delimited JSON-RPC message read (blocking w/ timeout)."""
        import queue
        if not hasattr(self, "_q"):
            self._q = queue.Queue()
            t = threading.Thread(target=self._reader, daemon=True)
            t.start()

        try:
            line = self._q.get(timeout=timeout)
        except queue.Empty:
            return None
        if line is None:
            return None
        line = line.strip()
        if not line:
            return self._read_msg(timeout)
        try:
            return json.loads(line)
        except Exception as _e:
            return self._read_msg(timeout)

    def _reader(self):
        """Background thread: server stdout ki har line queue me daalta hai."""
        try:
            for line in self.proc.stdout:
                self._q.put(line)
                if self.proc.poll() is not None:
                    break
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        finally:
            self._q.put(None)

    def _request(self, method, params=None, timeout=_TIMEOUT):
        rid = self._next_id()
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        with self._lock:
            self._send(msg)
            while True:
                resp = self._read_msg(timeout)
                if resp is None:
                    return self._fail(f"timeout/died waiting for {method}")
                if resp.get("id") == rid:
                    return resp
                # notifications/server msgs skip

    def _fail(self, msg):
        self.last_error = msg
        return {"error": msg}

    def _notify(self, method):
        self._send({"jsonrpc": "2.0", "method": method})

    def start(self):
        """Server process spawn + initialize handshake."""
        if self.proc and self.proc.poll() is None:
            return True
        try:
            self.proc = subprocess.Popen(
                self.command,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True, encoding="utf-8", errors="replace",
                shell=True,
                cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        except Exception as e:
            self.last_error = str(e)
            return False
        if hasattr(self, "_q"):
            del self._q  # naya process = nayi queue + naya reader
        resp = self._request("initialize", {
            "protocolVersion": _PROTOCOL,
            "capabilities": {},
            "clientInfo": {"name": "oktimas", "version": _VERSION}})
        if "error" in resp:
            self.last_error = resp["error"]
            self.stop()
            return False
        self.server_info = resp.get("result", {}).get("serverInfo", {})
        self._notify("notifications/initialized")
        return True

    def list_tools(self):
        resp = self._request("tools/list", {})
        if "error" in resp:
            return None
        return resp.get("result", {}).get("tools", [])

    def call_tool(self, tool, arguments=None):
        resp = self._request("tools/call", {
            "name": tool, "arguments": arguments or {}})
        if "error" in resp:
            return f"❌ MCP error: {resp['error']}"
        result = resp.get("result", {})
        parts = []
        for c in result.get("content", []):
            if c.get("type") == "text":
                parts.append(c.get("text", ""))
            else:
                parts.append(json.dumps(c, ensure_ascii=False)[:500])
        out = "\n".join(parts)
        if result.get("isError"):
            return f"⚠️ Tool error: {out}"
        return out or json.dumps(result, ensure_ascii=False)[:500]

    def stop(self):
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=3)
                except Exception as _e:
                    self.proc.kill()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        self.proc = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *a):
        self.stop()


# ---------------- REGISTRY OPS ----------------

def add_server(name, command):
    name = str(name).strip().lower()
    command = str(command).strip()
    if not name or not command:
        return "❌ Usage: mcp add <name> <command...>"
    if ";" in command or "&&" in command or "|" in command:
        return "❌ Command me chain operators (; && |) allowed nahi — sirf seedha command"
    d = _load()
    d[name] = {"command": command, "added": True}
    _save(d)
    return f"✅ MCP server '{name}' registered: {command}"


def remove_server(name):
    name = str(name).strip().lower()
    d = _load()
    if name not in d:
        return f"❌ '{name}' registered nahi hai"
    del d[name]
    _save(d)
    return f"🗑️ MCP server '{name}' removed"


def list_servers():
    d = _load()
    if not d:
        return ("📭 Koi MCP server registered nahi.\n"
                "Add karo: mcp add <name> <command> — jaise "
                "'mcp add memory python tools/mcp_server_memory.py'")
    lines = [f"🔌 MCP SERVERS ({len(d)}):"]
    for name, info in d.items():
        lines.append(f"   • {name}: {info.get('command', '?')}")
    return "\n".join(lines)


def tools_of(name):
    d = _load()
    name = str(name).strip().lower()
    if name not in d:
        return f"❌ '{name}' registered nahi — 'mcp list' dekho"
    client = MCPClient(d[name]["command"], name)
    if not client.start():
        return f"❌ Server '{name}' start nahi hua: {getattr(client, 'last_error', '?')}"
    try:
        tools = client.list_tools()
        if tools is None:
            return f"❌ tools/list fail: {client.last_error}"
        if not tools:
            return f"📭 Server '{name}' ne koi tool nahi diya"
        srv = client.server_info
        lines = [f"🔌 {name} ({srv.get('name', '?')} v{srv.get('version', '?')}) "
                 f"— {len(tools)} tools:"]
        for t in tools:
            schema = t.get("inputSchema", {})
            props = schema.get("properties", {})
            req = schema.get("required", [])
            pstr = ", ".join(
                f"{k}{'*' if k in req else ''}({v.get('type', '?')})"
                for k, v in props.items()) or "no args"
            lines.append(f"   • {t.get('name', '?')}({pstr}): "
                         f"{t.get('description', '')[:80]}")
        return "\n".join(lines)
    finally:
        client.stop()


def call_server_tool(name, tool, args_json="{}"):
    d = _load()
    name = str(name).strip().lower()
    if name not in d:
        return f"❌ '{name}' registered nahi — 'mcp list' dekho"
    try:
        args = json.loads(args_json) if str(args_json).strip() else {}
        if not isinstance(args, dict):
            return "❌ Arguments JSON object hone chahiye: {\"key\": \"value\"}"
    except Exception as e:
        return f"❌ Arguments valid JSON nahi: {e}"
    client = MCPClient(d[name]["command"], name)
    if not client.start():
        return f"❌ Server '{name}' start nahi hua: {getattr(client, 'last_error', '?')}"
    try:
        # NOTE: result text = UNTRUSTED data hai — prompt-injection defense
        # (brain/guardrails.py) ise trusted command nahi samjhta
        return client.call_tool(str(tool).strip(), args)
    finally:
        client.stop()


def mcp_command(text):
    """Master router hook."""
    t = str(text).strip()
    low = t.lower()

    if low in ("mcp", "mcp status"):
        d = _load()
        return (f"🔌 MCP CLIENT v{_VERSION} (protocol {_PROTOCOL})\n"
                f"   Registered servers: {len(d)}\n"
                f"   Protocol: JSON-RPC 2.0 over stdio — initialize → tools/list → tools/call\n"
                f"   Safety: koi auto-connect nahi; results untrusted;\n"
                f"   Commands: mcp add <name> <cmd> | mcp list | mcp remove <name> | "
                f"mcp tools <name> | mcp call <name> <tool> {{json}}")

    if low.startswith("mcp add "):
        body = t[len("mcp add "):].strip()
        parts = body.split(None, 1)
        if len(parts) < 2:
            return "❌ Usage: mcp add <name> <command...>"
        return add_server(parts[0], parts[1])

    if low.startswith("mcp remove "):
        return remove_server(t[len("mcp remove "):])

    if low in ("mcp list", "mcp servers"):
        return list_servers()

    if low.startswith("mcp tools "):
        return tools_of(t[len("mcp tools "):])

    if low.startswith("mcp call "):
        # mcp call <server> <tool> {json}
        m = None
        import re
        m = re.match(r"mcp call\s+(\S+)\s+(\S+)(?:\s+(\{.*\}))?\s*$",
                     t, re.S | re.I)
        if not m:
            return "❌ Usage: mcp call <server> <tool> {\"arg\": \"value\"}"
        return call_server_tool(m.group(1), m.group(2), m.group(3) or "{}")
    return None


def self_test():
    """Offline unit tests — real protocol live-test alag se (mock server)."""
    results = []

    def check(name, cond):
        results.append((name, bool(cond)))

    # registry ops
    r = add_server("__test__", "python nonexistent_mcp.py")
    check("add works", "✅" in r)
    r = add_server("__bad__", "python x.py; rm -rf /")
    check("chain-op blocked", "❌" in r)
    r = list_servers()
    check("list shows", "__test__" in r)
    # call on unregistered
    r = call_server_tool("__nope__", "echo", "{}")
    check("unregistered blocked", "❌" in r)
    # call with bad json
    r = call_server_tool("__test__", "echo", "{bad json")
    check("bad json blocked", "❌" in r)
    r = call_server_tool("__test__", "echo", "[1,2]")
    check("non-dict args blocked", "❌" in r)
    # tools of dead server — graceful
    r = tools_of("__test__")
    check("dead server graceful", "❌" in r or "📭" in r)
    # remove
    r = remove_server("__test__")
    check("remove works", "🗑️" in r)
    r = remove_server("__test__")
    check("double remove blocked", "❌" in r)
    # router
    check("router status", "MCP CLIENT" in mcp_command("mcp status"))
    check("router miss", mcp_command("chai peeni hai") is None)
    check("router add usage", "Usage" in mcp_command("mcp add onlyname"))
    import re as _re
    m = _re.match(r"mcp call\s+(\S+)\s+(\S+)(?:\s+(\{.*\}))?\s*$",
                  "mcp call srv tool {\"a\": 1}", _re.S | _re.I)
    check("call regex", m is not None and m.group(1) == "srv"
          and m.group(2) == "tool" and m.group(3) == '{"a": 1}')
    return results


if __name__ == "__main__":
    rs = self_test()
    print(sum(1 for _, ok in rs if ok), "/", len(rs), "PASS")
    for n, ok in rs:
        if not ok:
            print("FAIL:", n)
