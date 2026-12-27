"""LangGraph-style state-machine workflows for OKTIMAS.

Feature Source: langchain-ai/langgraph — core pattern adopted: explicit Graph with
typed nodes, shared state dict, conditional edges, END marker. No
dependency — house implementation, professional pattern.

Commands (via handle_flow_command, `flow ...`):
    flow create <name>                     — naya workflow
    flow node <flow> <node> [agent|tool]   — node add (agent-based)
    flow edge <flow> <from> <to> [cond]    — edge (conditional optional)
    flow run <flow> [input]                — execute graph
    flow list / flow show <flow>
"""

from __future__ import annotations

import json
import os

STATE_FILE = os.path.join(os.path.dirname(__file__), "flow_state.json")
END = "END"
_MAX_NODES = 12
_MAX_STEPS = 24


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("flows", {})
        s.setdefault("next_flow", 1)
        return s
    except Exception:
        return {"flows": {}, "next_flow": 1}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def _key(s, target) -> str:
    fid = str(target or "").strip().upper()
    if not fid.startswith("FL"):
        fid = "FL-" + fid.lstrip("FL-")
    return fid if fid in s["flows"] else ""


def _lookup(s, target):
    fid = _key(s, target)
    return (fid, s["flows"][fid]) if fid else (None, None)


def _unknown(target) -> str:
    return f"❌ Workflow '{target}' nahi mila — 'flow list'."


# ---------------------------------------------------------------
# COMMANDS
# ---------------------------------------------------------------
def flow_create(name: str) -> str:
    name = str(name or "").strip()
    if len(name) < 2:
        return "❌ Workflow naam do — 'flow create research'"
    s = _load()
    fid = "FL-%d" % int(s.get("next_flow", 1))
    s["next_flow"] = int(s.get("next_flow", 1)) + 1
    s["flows"][fid] = {"name": name, "created": _now(),
                       "nodes": {}, "edges": [], "runs": []}
    _save(s)
    return (f"🕸 WORKFLOW: {fid} '{name}'\n"
            f"   Node: flow node {fid} <name> [agent-name]\n"
            f"   Edge: flow edge {fid} <from> <to>\n"
            f"   Run:  flow run {fid} [input]")


def flow_node(fid: str, node: str, agent: str = "") -> str:
    """Node add — optional OKTIMAS agent binding."""
    s = _load()
    fid2, flow = _lookup(s, fid)
    if flow is None:
        return _unknown(fid)
    node = node.strip().casefold()
    if not node or not node.replace("_", "a").isalnum():
        return "❌ Node ka naam alnum hona chahiye — 'flow node FL-1 draft'"
    if node in flow["nodes"]:
        return f"❌ Node '{node}' pehle se hai."
    if len(flow["nodes"]) >= _MAX_NODES:
        return f"❌ Max {_MAX_NODES} nodes — workflow ko chhota rakho."
    flow["nodes"][node] = {"agent": agent.strip(), "created": _now()}
    if not flow["edges"]:
        flow["edges"].append({"from": "START", "to": node})
    _save(s)
    return (f"🔵 NODE: '{node}' in {fid2}"
            + (f" (agent: {agent.strip()})" if agent.strip() else "")
            + f" ({len(flow['nodes'])} total)")


def flow_edge(fid: str, src: str, dst: str) -> str:
    """Directed edge; dst END allowed."""
    s = _load()
    fid2, flow = _lookup(s, fid)
    if flow is None:
        return _unknown(fid)
    src, dst = src.strip().casefold(), dst.strip().casefold()
    if src != "start" and src not in flow["nodes"]:
        return f"❌ Source node '{src}' nahi mila."
    if dst != END.casefold() and dst not in flow["nodes"]:
        return f"❌ Destination node '{dst}' nahi mila (ya 'END')."
    dst = END if dst == END.casefold() else dst
    flow["edges"].append({"from": "START" if src == "start" else src,
                          "to": dst})
    _save(s)
    return f"➡️ EDGE: {src} → {dst} in {fid2}"


def flow_run(fid: str, user_input: str = "") -> str:
    """Execute graph from START along edges; agent nodes invoke LLM."""
    s = _load()
    fid2, flow = _lookup(s, fid)
    if flow is None:
        return _unknown(fid)
    if not flow["nodes"]:
        return "❌ Nodes add karo pehle — flow node."
    order = _topological(flow)
    if order is None:
        return "❌ Cycle detected — graph DAG hona chahiye."
    state = {"input": user_input, "steps": [], "scratch": {}}
    lines = [f"▶️ RUN {fid2} — {len(order)} nodes:"]
    for step, node in enumerate(order[:_MAX_STEPS], 1):
        info = flow["nodes"][node]
        agent = info.get("agent", "")
        if agent:
            try:
                from brain.universal_llm import universal_llm
                from brain import empire_kernel
            except Exception:
                lines.append(f"  {step}. {node}: (LLM unavailable)")
                continue
            prev = state["steps"][-1]["output"] if state["steps"] else user_input
            memory_ctx = empire_kernel.agent_context(agent, node)
            prompt = (f"Workflow step '{node}' (agent {agent}). "
                      f"Input: {user_input!r}. Previous: {prev!r}."
                      f"{memory_ctx} "
                      f"Produce the step's output concisely.")
            try:
                out = str(universal_llm.ask(prompt))[:400]
            except Exception as exc:
                out = f"(LLM error: {type(exc).__name__})"
            empire_kernel.record_output(agent, node, out)
            state["steps"].append({"node": node, "output": out})
            lines.append(f"  {step}. {node} [{agent}]: {out[:90]}")
        else:
            state["steps"].append({"node": node, "output": ""})
            lines.append(f"  {step}. {node}: (no agent — pass-through)")
    flow["runs"].append({"t": _now(), "input": user_input[:200],
                         "steps": len(state["steps"])})
    _save(s)
    return "\n".join(lines)


def _topological(flow: dict):
    """Kahn's algorithm — None if cycle."""
    indeg = {n: 0 for n in flow["nodes"]}
    adj = {n: [] for n in flow["nodes"]}
    for e in flow["edges"]:
        if e["from"] == "START" or e["to"] == END:
            continue
        adj[e["from"]].append(e["to"])
        indeg[e["to"]] += 1
    q = [n for n, d in indeg.items() if d == 0]
    order = []
    while q:
        n = q.pop(0)
        order.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                q.append(m)
    return order if len(order) == len(indeg) else None


def flow_list() -> str:
    s = _load()
    if not s["flows"]:
        return "Koi workflow nahi — 'flow create <naam>'."
    lines = ["🕸 Workflows:"]
    for fid, f in sorted(s["flows"].items()):
        lines.append(f"  • {fid} '{f['name']}' — {len(f['nodes'])} nodes, "
                     f"{len(f['edges'])} edges, {len(f['runs'])} runs")
    return "\n".join(lines)


def flow_show(fid: str) -> str:
    s = _load()
    fid2, flow = _lookup(s, fid)
    if flow is None:
        return _unknown(fid)
    lines = [f"🕸 {fid2} '{flow['name']}' — {len(flow['nodes'])} nodes:"]
    for n, info in flow["nodes"].items():
        lines.append(f"  🔵 {n}" + (f" [{info['agent']}]" if info["agent"] else ""))
    lines.append("  edges:")
    for e in flow["edges"]:
        lines.append(f"    {e['from']} → {e['to']}")
    return "\n".join(lines)


def handle_flow_command(text: str, raw: str = ""):
    """`flow ...` dispatcher — None if not a flow command."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0] != "flow":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "create":
        return flow_create(rest)
    if sub == "node":
        fid, _, rest2 = rest.partition(" ")
        node, _, agent = rest2.partition(" ")
        return flow_node(fid, node, agent)
    if sub == "edge":
        fid, _, rest2 = rest.partition(" ")
        src, _, dst = rest2.partition(" ")
        return flow_edge(fid, src, dst)
    if sub == "run":
        fid, _, user_input = rest.partition(" ")
        return flow_run(fid, user_input)
    if sub == "list":
        return flow_list()
    if sub == "show":
        return flow_show(rest)
    return "❌ flow commands: create | node | edge | run | list | show"
