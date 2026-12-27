"""MCP + LangChain/LangGraph deep-links kit — Wave-6B part 2.

modelcontextprotocol/servers + python-sdk, langchain, langgraph house-links.
Offline-safe. Credits: respective repos (MIT/Apache).
"""
from __future__ import annotations

# ---- MCP servers registry (house catalog of standard servers) ----
MCP_SERVERS = {
    "filesystem": "read/write files in allowed roots",
    "git": "repo status/diff/log via MCP",
    "fetch": "fetch web pages → markdown",
    "memory": "knowledge-graph persistent memory",
    "sqlite": "schema-inspect + query DB",
    "puppeteer": "browser automation server",
    "everything": "test server (all features)",
}

MCP_TOOLS = ["list_tools", "call_tool", "resources/list", "prompts/get"]


def mcp_catalog() -> str:
    out = ["⚡ MCP servers catalog (modelcontextprotocol):"]
    out += ["  • %-12s %s" % (k, v) for k, v in MCP_SERVERS.items()]
    out.append("Client verbs: " + ", ".join(MCP_TOOLS))
    return "\n".join(out)


def mcp_client_sim(server: str, tool: str, args: str = "") -> str:
    """Simulate an MCP call round-trip (real transport queued: pip mcp)."""
    if server not in MCP_SERVERS:
        return "❌ unknown server; have: " + ", ".join(MCP_SERVERS)
    return ("⚡ MCP→%s.%s(%s) → ok (simulated; real via `pip install mcp`)"
            % (server, tool, args or "…"))


# ---- LangChain / LangGraph status (already installed earlier) ----
def lc_status() -> str:
    import importlib.util as u
    lc = bool(u.find_spec("langchain"))
    lg = bool(u.find_spec("langgraph"))
    return ("⚡ langchain: %s | langgraph: %s"
            % ("installed ✅" if lc else "missing",
               "installed ✅" if lg else "missing"))


def lg_graph_spec(nodes: list, edges: list) -> str:
    """Describe a LangGraph StateGraph plan (design aid)."""
    out = ["⚡ LangGraph spec:", "  nodes: " + ", ".join(nodes),
           "  edges: " + " → ".join(edges)]
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    a = sys.argv[1] if len(sys.argv) > 1 else "all"
    if a == "mcp":
        print(mcp_catalog())
    elif a == "lc":
        print(lc_status())
    elif a == "lg":
        print(lg_graph_spec(["plan", "act", "review"],
                            ["plan", "act", "review", "plan"]))
    else:
        print(mcp_catalog()); print(); print(lc_status())
