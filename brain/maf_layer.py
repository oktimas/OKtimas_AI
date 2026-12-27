"""MAF pattern — middleware/handoff/declarative-agents for OKTIMAS.

Feature Source: microsoft/agent-framework (MIT). Three signature capabilities
adopted (house impl, no dependency):

1. MIDDLEWARE PIPELINE — request/response interceptors around agent run
   (logging, redaction, rate-limit hooks).
2. HANDOFF ORCHESTRATION — agent A finishes, hands context to agent B
   (triage pattern).
3. DECLARATIVE AGENTS — YAML-defined agents (name, instructions, tools)
   loaded at runtime.

Commands:
    maf middleware <agent> <action>    — middleware demo/registry
    maf handoff "<task>"              — triage → specialist handoff
    maf yaml <file>                   — declarative agent load/run
    maf list                          — registered agents
"""

from __future__ import annotations

import json
import os
import re
import time

try:
    import yaml  # optional — fallback parser below
    YAML_OK = True
except Exception:
    YAML_OK = False


def _mini_yaml(text: str) -> dict:
    """House mini-YAML parser (top-level keys + lists) — pyyaml-free."""
    spec, current_list = {}, None
    for line in str(text or "").splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        stripped = line.strip()
        if stripped.startswith("- "):
            if current_list is not None:
                spec[current_list].append(stripped[2:].strip())
            continue
        m = re.match(r"^([\w_]+):\s*(.*)$", stripped)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val:
                spec[key] = val.strip("'\"")
                current_list = None
            else:
                spec[key] = []
                current_list = key
    return spec

STATE_FILE = os.path.join(os.path.dirname(__file__), "maf_state.json")


# ---------------------------------------------------------------
# 1. MIDDLEWARE PIPELINE
# ---------------------------------------------------------------
MIDDLEWARE_REGISTRY = {
    "logging": {"stage": "both",
                "fn": "log request/response to maf_state"},
    "redact_secrets": {"stage": "request",
                       "fn": "mask api keys/passwords in prompt"},
    "rate_limit": {"stage": "request", "fn": "max 10 req/min per agent"},
    "upper_case": {"stage": "response", "fn": "demo transform"},
}


def run_middleware_chain(agent: str, prompt: str,
                         middlewares: list) -> dict:
    """Request → middlewares → LLM → response middlewares."""
    ctx = {"agent": agent, "prompt": prompt, "meta": {},
           "blocked": None}
    # request phase
    for mw in middlewares:
        spec = MIDDLEWARE_REGISTRY.get(mw)
        if not spec or spec["stage"] not in ("request", "both"):
            continue
        if mw == "redact_secrets":
            ctx["prompt"] = re.sub(
                r"(?i)(api[_-]?key|password|passwd|token|secret|credential)\s*[:=]\s*\S+",
                r"\1=[REDACTED]", ctx["prompt"])
            # generic secret=value (jaise key=abc123) bhi pakdo
            ctx["prompt"] = re.sub(
                r"(?i)\b(key|token|secret)\s*=\s*[\w\-]{8,}\b",
                r"\1=[REDACTED]", ctx["prompt"])
        elif mw == "rate_limit":
            s = _load()
            window = int(time.time() // 60)
            key = f"rl:{agent}:{window}"
            count = s.get(key, 0) + 1
            s[key] = count
            s["runs"] = s.get("runs", [])[-20:]
            _save(s)
            if count > 10:
                ctx["blocked"] = f"rate_limit exceeded ({count}/min)"
                return ctx
        elif mw == "logging":
            ctx["meta"].setdefault("request_log", []).append(_now())
    # LLM call (house facade)
    try:
        from brain.universal_llm import universal_llm
        out = str(universal_llm.ask(ctx["prompt"]) or "")
    except Exception as exc:
        out = f"(LLM unavailable: {type(exc).__name__})"
    ctx["response"] = out
    # response phase
    for mw in reversed(middlewares):
        spec = MIDDLEWARE_REGISTRY.get(mw)
        if not spec or spec["stage"] not in ("response", "both"):
            continue
        if mw == "logging":
            ctx["meta"].setdefault("response_log", []).append(_now())
        elif mw == "upper_case":
            ctx["response"] = ctx["response"].upper()
    return ctx


# ---------------------------------------------------------------
# 2. HANDOFF ORCHESTRATION (triage pattern)
# ---------------------------------------------------------------
SPECIALISTS = {
    "code": {"agent": "coder", "layer": "brain.hands_layer"},
    "research": {"agent": "researcher", "layer": "brain.deep_research"},
    "browser": {"agent": "browser", "layer": "brain.stagehand_layer"},
    "data": {"agent": "analyst", "layer": "brain.memory_layer"},
    "general": {"agent": "planner", "layer": "brain.flow_layer"},
}


def triage_and_handoff(task: str) -> str:
    """Triage agent decides specialist → hands off with context."""
    task = str(task or "").strip()
    if len(task) < 4:
        return "❌ Task do — 'maf handoff fix the login bug'"
    kind = _classify_task(task)
    spec = SPECIALISTS[kind]
    # handoff context package (MAF pattern: full conversation transfer)
    package = {
        "from": "triage", "to": spec["agent"],
        "task": task[:300], "kind": kind,
        "context": {"ts": _now(), "priority": "normal"},
    }
    s = _load()
    s.setdefault("handoffs", []).append(package)
    s["handoffs"] = s["handoffs"][-20:]
    _save(s)
    return (f"🤝 HANDOFF: triage → {spec['agent']} (kind: {kind})\n"
            f"   Task: {task[:90]}\n"
            f"   Layer: {spec['layer']}\n"
            f"   Context package: transferred ✓")


def _classify_task(task: str) -> str:
    low = task.casefold()
    if re.search(r"\b(code|fix|bug|refactor|implement|test|build)\b", low):
        return "code"
    if re.search(r"\b(research|find|compare|analyze|investigate)\b", low):
        return "research"
    if re.search(r"\b(browser|website|click|scrape|crawl)\b", low):
        return "browser"
    if re.search(r"\b(data|csv|excel|memory|store)\b", low):
        return "data"
    return "general"


# ---------------------------------------------------------------
# 3. DECLARATIVE AGENTS (YAML)
# ---------------------------------------------------------------
DEFAULT_YAML = """name: summarizer
instructions: Summarize input in exactly 3 bullet points.
tools:
  - memory_search
  - web_search
middleware:
  - logging
  - redact_secrets
"""


def run_yaml_agent(yaml_path: str, prompt: str) -> str:
    """YAML-defined agent load + middleware-wrapped run."""
    path = str(yaml_path or "").strip()
    if not path or not os.path.isfile(path):
        # demo mode — default agent bana kar dikhao
        return _demo_yaml_run(prompt)
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except Exception as exc:
        return f"❌ Read fail: {exc}"
    spec = _parse_yaml(text)
    if not spec.get("name"):
        return "❌ YAML mein 'name' field zaroori hai."
    mws = [m for m in spec.get("middleware", [])
           if m in MIDDLEWARE_REGISTRY]
    ctx = run_middleware_chain(spec["name"], prompt, mws)
    if ctx.get("blocked"):
        return f"⛔ BLOCKED: {ctx['blocked']}"
    return (f"📄 DECLARATIVE AGENT '{spec['name']}'\n"
            f"   tools: {', '.join(spec.get('tools', [])) or '—'}\n"
            f"   middleware: {', '.join(mws) or '—'}\n"
            f"   prompt(processed): {ctx['prompt'][:150]}\n"
            f"   response: {ctx['response'][:400]}")


def _parse_yaml(text: str) -> dict:
    if YAML_OK:
        try:
            import yaml
            return yaml.safe_load(text) or {}
        except Exception:
            pass
    return _mini_yaml(text)


def _demo_yaml_run(prompt: str) -> str:
    """Built-in demo declarative agent."""
    spec = _parse_yaml(DEFAULT_YAML)
    ctx = run_middleware_chain(spec["name"], prompt,
                               spec.get("middleware", []))
    if ctx.get("blocked"):
        return f"⛔ BLOCKED: {ctx['blocked']}"
    return (f"📄 DEMO DECLARATIVE AGENT '{spec['name']}'\n"
            f"   (apni YAML file do: maf yaml <path> <prompt>)\n"
            f"   middleware: logging + redact_secrets\n"
            f"   prompt after redaction: {ctx['prompt'][:150]}\n"
            f"   response: {ctx['response'][:300]}")


# ---------------------------------------------------------------
# HELPERS + DISPATCHER
# ---------------------------------------------------------------
def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {}
    except Exception:
        return {}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def maf_list() -> str:
    lines = ["🤖 MAF REGISTRY:"]
    lines.append("  middleware: " + ", ".join(MIDDLEWARE_REGISTRY))
    lines.append("  specialists: " + ", ".join(SPECIALISTS))
    s = _load()
    lines.append(f"  handoffs recorded: {len(s.get('handoffs', []))}")
    return "\n".join(lines)


def handle_maf_command(text: str, raw: str = ""):
    """`maf ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "maf":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "handoff":
        return triage_and_handoff(rest)
    if sub == "middleware":
        agent, _, prompt = rest.partition(" ")
        ctx = run_middleware_chain(agent.strip() or "demo",
                                   prompt.strip() or "test prompt",
                                   ["logging", "redact_secrets"])
        if ctx.get("blocked"):
            return f"⛔ {ctx['blocked']}"
        return (f"⚙️ MIDDLEWARE RUN [{agent}]:\n"
                f"   prompt(redacted): {ctx['prompt'][:120]}\n"
                f"   response: {ctx['response'][:250]}")
    if sub == "yaml":
        path, _, prompt = rest.partition(" ")
        return run_yaml_agent(path, prompt.strip() or "hello")
    if sub == "list":
        return maf_list()
    return ("❌ maf commands: handoff <task> | middleware <agent> <prompt> "
            "| yaml <file> <prompt> | list")
