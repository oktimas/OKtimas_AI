"""Wave-3 implementations for batch #161-#852 (#261-#310): MCP + API contracts.

Behind these repos:

  mcp-host    inspector, registry, MetaMCP, Docker MCP Gateway, mcp-proxy,
              Supergateway, mcp-agent, mcp-use, FastAPI-MCP, Smithery CLI
  mcp-server  genai-toolbox, GitHub, Playwright, Context7, Serena, Chrome
              DevTools, Notion, Stripe, Supabase, Figma, Terraform, Kubernetes,
              Grafana, Sentry, Atlassian, Exa, Tavily, Apify, Browserbase, ROS
  api-codegen Swagger UI, Scalar, Fern, Kiota, oapi-codegen, ogen,
              openapi-typescript, Orval, openapi-python-client, AsyncAPI,
              GraphQL.js, Apollo, Yoga

House code, stdlib only, offline.  No server is started, no spec is fetched, no
code is generated to disk: every op is a plan, a validation or an audit of data
the caller supplies.  That is what makes it safe to run next to the Trust Core.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith(("[", "{")):
            try:
                parsed = json.loads(text)
                return parsed if isinstance(parsed, list) else [parsed]
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _as_dict(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("{"):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                pass
    return {}


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


_TRANSPORTS = {
    "stdio": {"network": False, "auth": False, "note": "local child process"},
    "sse": {"network": True, "auth": True, "note": "HTTP server-sent events"},
    "http": {"network": True, "auth": True, "note": "streamable HTTP"},
    "websocket": {"network": True, "auth": True, "note": "bidirectional socket"},
}


# =========================================================================== #
# mcp-host
# =========================================================================== #
def mcp_config(servers: Any = None, transport: str = "stdio",
               auth: Any = None) -> Dict[str, Any]:
    """Build a validated MCP client config and flag unsafe server entries.

    Accepts a list of `{"name", "command"|"url", "env", "tools"}`.  The output is
    the shape an MCP client config expects, plus the security review inline.
    """
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(servers)]
    if not rows:
        return _missing("servers", [{"name": "github", "command": "npx -y @mcp/github",
                                     "env": {"GITHUB_TOKEN": "vault"}}])
    default_transport = rb.clean(transport or "stdio", 20).lower()
    if default_transport not in _TRANSPORTS:
        default_transport = "stdio"
    auth_cfg = _as_dict(auth)
    config, warnings = {}, []
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        if not name:
            warnings.append("a server has no name")
            continue
        kind = rb.clean(row.get("transport") or default_transport, 20).lower()
        if kind not in _TRANSPORTS:
            warnings.append("%s: unknown transport %r, using stdio" % (name, kind))
            kind = "stdio"
        entry: Dict[str, Any] = {"transport": kind}
        command = rb.clean(row.get("command") or "", 300)
        url = rb.clean(row.get("url") or "", 300)
        if kind == "stdio":
            if not command:
                warnings.append("%s: stdio transport needs a command" % name)
            entry["command"] = command
        else:
            if not url:
                warnings.append("%s: %s transport needs a url" % (name, kind))
            entry["url"] = url
            if not url.startswith("https://") and "localhost" not in url and "127.0.0.1" not in url:
                warnings.append("%s: remote MCP over plain HTTP" % name)
        env = _as_dict(row.get("env"))
        if env:
            entry["env"] = {rb.clean(k, 60): rb.clean(v, 300) for k, v in env.items()}
            for key, value in entry["env"].items():
                if re.search(r"(TOKEN|KEY|SECRET|PASSWORD)", key, re.I):
                    if not re.search(r"(vault|env:|secret:|\\$\\{)", str(value), re.I):
                        warnings.append("%s: %s looks like an inline secret" % (name, key))
        tools = [rb.clean(t, 60) for t in _as_list(row.get("tools")) if rb.clean(t, 60)]
        if tools:
            entry["allowed_tools"] = tools
        config[name] = entry
    return {"ok": True, "servers": config, "count": len(config),
            "transport_default": default_transport,
            "auth": {"configured": bool(auth_cfg), "mode": rb.clean(auth_cfg.get("mode") or "", 40)},
            "warnings": warnings,
            "rule": "secrets come from the vault/env at run time, never inline",
            "verdict": "valid" if not warnings else "%d warning(s)" % len(warnings)}


def mcp_route(servers: Any = None, request: str = "") -> Dict[str, Any]:
    """Pick the MCP server that owns a request, from declared tool names.

    A gateway routes by capability, not by preference: the request is matched
    against each server's `tools`, and the best overlap wins.  Ties are reported
    instead of hidden, because an ambiguous route is a config bug.
    """
    text = rb.clean(request, 400).lower()
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(servers)]
    if not rows or not text:
        return _missing("servers and request",
                        {"servers": [{"name": "github", "tools": ["create_issue", "search_code"]},
                                     {"name": "notion", "tools": ["search_pages"]}],
                         "request": "create an issue for the failing test"})
    wanted = set(rb.tokens(text))
    scored = []
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        if not name:
            continue
        tools = [rb.clean(t, 60) for t in _as_list(row.get("tools")) if rb.clean(t, 60)]
        score = 0
        hits = []
        for tool in tools:
            overlap = wanted & set(rb.tokens(tool.replace("_", " ")))
            bonus = 2 if tool.lower() in text else 0
            if overlap or bonus:
                score += len(overlap) + bonus
                hits.append(tool)
        scored.append({"server": name, "score": score, "tools": hits})
    scored.sort(key=lambda r: -r["score"])
    best = scored[0] if scored else None
    ties = [r["server"] for r in scored if best and r["score"] == best["score"] and r["score"] > 0]
    return {"ok": True, "request": rb.clean(request, 200), "ranked": scored[:10],
            "target": best["server"] if best and best["score"] > 0 else None,
            "target_tools": best["tools"] if best else [],
            "ambiguous": ties if len(ties) > 1 else [],
            "verdict": ("no server declares a matching tool" if not best or best["score"] == 0
                        else "ambiguous route" if len(ties) > 1 else "routed")}


def mcp_capability_check(server: Any = None, requires: Any = None) -> Dict[str, Any]:
    """Check a server against required capabilities, and name what it lacks."""
    cfg = _as_dict(server)
    if not cfg:
        return _missing("server", {"name": "filesystem", "tools": ["read_file", "write_file"],
                                   "transport": "stdio"})
    need = [rb.clean(r, 60) for r in _as_list(requires) if rb.clean(r, 60)]
    have = [rb.clean(t, 60) for t in _as_list(cfg.get("tools") or cfg.get("capabilities"))
            if rb.clean(t, 60)]
    lower_have = {t.lower() for t in have}
    missing = [r for r in need if r.lower() not in lower_have
               and not any(r.lower() in h for h in lower_have)]
    transport = rb.clean(cfg.get("transport") or "stdio", 20).lower()
    spec = _TRANSPORTS.get(transport, _TRANSPORTS["stdio"])
    risks = []
    if "write" in " ".join(lower_have) or "delete" in " ".join(lower_have):
        risks.append("server can mutate state; gate it behind approval")
    if spec["network"] and not cfg.get("auth"):
        risks.append("networked server without declared auth")
    if "/" in rb.clean(cfg.get("command") or "", 300) and transport == "stdio":
        pass  # a path command is normal for stdio servers
    return {"ok": True, "server": rb.clean(cfg.get("name") or "", 60) or "unnamed",
            "transport": transport, "have": have, "required": need,
            "missing": missing, "risks": risks,
            "verdict": ("all capabilities present" if not missing
                        else "missing: %s" % ", ".join(missing))}


def mcp_gateway_plan(servers: Any = None, mode: str = "aggregate") -> Dict[str, Any]:
    """Plan a gateway in front of several MCP servers: namespacing and conflicts.

    Real gateways must avoid two servers exposing the same tool name; this
    detects that collision and proposes the `server__tool` namespacing.
    """
    rows = [s if isinstance(s, dict) else {"name": rb.clean(s, 60)} for s in _as_list(servers)]
    if not rows:
        return _missing("servers", [{"name": "github", "tools": ["create_issue"]},
                                    {"name": "notion", "tools": ["create_page"]}])
    gateway_mode = rb.clean(mode or "aggregate", 20).lower()
    owners: Dict[str, List[str]] = {}
    per_server = {}
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        if not name:
            continue
        tools = [rb.clean(t, 60) for t in _as_list(row.get("tools")) if rb.clean(t, 60)]
        per_server[name] = tools
        for tool in tools:
            owners.setdefault(tool.lower(), []).append(name)
    collisions = {tool: owners[tool] for tool in owners if len(owners[tool]) > 1}
    namespaced = {server: ["%s__%s" % (server, t) for t in tools]
                  for server, tools in per_server.items()}
    return {"ok": True, "mode": gateway_mode, "servers": len(per_server),
            "tool_count": len(owners), "collisions": collisions,
            "namespaced": namespaced,
            "health": ["ping each server on start", "cap the retry count",
                       "cache the tool list with a short TTL"],
            "verdict": ("collisions must be namespaced first" if collisions
                        else "clean aggregate gateway")}


# =========================================================================== #
# mcp-server
# =========================================================================== #
def mcp_tool_surface(tools: Any = None) -> Dict[str, Any]:
    """Describe a server's tool surface: count, risk classes, token cost."""
    rows = [t if isinstance(t, dict) else {"name": rb.clean(t, 60)} for t in _as_list(tools)]
    if not rows:
        return _missing("tools", [{"name": "read_file", "desc": "read a path"},
                                   {"name": "delete_branch", "desc": "delete a git branch"}])
    surface, risk_counts = [], {"read": 0, "write": 0, "destructive": 0}
    tokens = 0
    for row in rows:
        name = rb.clean(row.get("name") or "", 60)
        if not name:
            continue
        desc = rb.clean(row.get("desc") or row.get("description") or "", 300)
        # Tool names use snake_case, so `\bdelete\b` never matches "delete_branch".
        # Normalise the separators before classifying.
        low = (name.replace("_", " ").replace("-", " ") + " " + desc).lower()
        if re.search(r"\b(delete|remove|drop|purge|destroy|truncate|revoke)\b", low):
            risk = "destructive"
        elif re.search(r"\b(create|write|update|set|push|merge|send|post|put|patch)\b", low):
            risk = "write"
        else:
            risk = "read"
        risk_counts[risk] += 1
        tokens += len(name.split("_")) + len(desc.split())
        surface.append({"name": name, "risk": risk,
                        "needs_approval": risk != "read"})
    return {"ok": True, "surface": surface, "count": len(surface),
            "risk": risk_counts, "approx_tokens": tokens,
            "advice": ("a large destructive surface should be exposed as a narrow "
                       "allow-list, not the whole server" if risk_counts["destructive"] > 3
                       else "surface is reasonable"),
            "verdict": "%d destructive tools need an approval gate" % risk_counts["destructive"]}


def mcp_risk_review(tools: Any = None, server: str = "") -> Dict[str, Any]:
    """Security review of an MCP server's declared tools.

    Checks the three real risks: unbounded shell/eval, broad file writes, and
    exfiltration-shaped tools (send/upload/post to an arbitrary URL).
    """
    rows = [t if isinstance(t, dict) else {"name": rb.clean(t, 60)} for t in _as_list(tools)]
    label = rb.clean(server, 60) or "server"
    if not rows:
        return _missing("tools", ["run_shell", "write_file", "http_post"])
    findings = []
    for row in rows:
        raw_name = rb.clean(row.get("name") or "", 60)
        desc = rb.clean(row.get("desc") or row.get("description") or "", 300)
        # snake_case tool names: normalise separators so word boundaries work.
        name = raw_name.replace("_", " ").replace("-", " ").lower()
        blob = name + " " + desc.lower()
        if re.search(r"\b(shell|exec|eval|subprocess|system)\b", blob):
            findings.append({"tool": raw_name, "severity": "critical", "code": "arbitrary-exec",
                             "detail": "executes caller-supplied commands"})
        if (re.search(r"\b(write|edit|patch|create)\b.*\b(file|path|disk)\b", blob)
                or "file write" in name):
            findings.append({"tool": raw_name, "severity": "high", "code": "file-write",
                             "detail": "writes to caller-chosen paths"})
        if re.search(r"\b(url|endpoint|webhook)\b", blob) and re.search(
                r"\b(post|send|upload|publish|request)\b", blob):
            findings.append({"tool": raw_name, "severity": "high", "code": "egress",
                             "detail": "can send data to a caller-chosen destination"})
        if re.search(r"\b(credential|token|secret|password|key)\b", blob) and "read" in blob:
            findings.append({"tool": raw_name, "severity": "critical", "code": "secret-read",
                             "detail": "can read credentials"})
    order = {"critical": 3, "high": 2, "medium": 1}
    worst = max((order.get(f["severity"], 0) for f in findings), default=0)
    return {"ok": True, "server": label, "findings": findings,
            "critical": sum(1 for f in findings if f["severity"] == "critical"),
            "verdict": ("unsafe surface" if worst >= 3 else "needs gating" if worst == 2
                        else "acceptable"),
            "gating": ["allow-list the tools that are actually needed",
                       "require approval for write/destructive tools",
                       "pin the destination for any egress tool"]}


def mcp_args_plan(schema: Any = None, values: Any = None) -> Dict[str, Any]:
    """Validate call arguments against a tool's input schema before calling it.

    Catches the two failure modes that waste a round-trip: a missing required
    argument, and an argument of the wrong type.
    """
    spec = _as_dict(schema)
    given = _as_dict(values)
    if not spec:
        return _missing("schema", {"type": "object",
                                   "properties": {"path": {"type": "string"}},
                                   "required": ["path"]})
    props = spec.get("properties") or {}
    required = [rb.clean(r, 60) for r in _as_list(spec.get("required")) if rb.clean(r, 60)]
    type_map = {"string": str, "integer": int, "number": (int, float),
                "boolean": bool, "array": list, "object": dict}
    problems, clean_args = [], {}
    for key in required:
        if key not in given:
            problems.append("missing required argument: %s" % key)
    for key, value in given.items():
        rule = props.get(key)
        if not isinstance(rule, dict):
            if spec.get("additionalProperties") is False:
                problems.append("unexpected argument: %s" % key)
            continue
        expected = rb.clean(rule.get("type") or "", 20).lower()
        want = type_map.get(expected)
        if want and not isinstance(value, want):
            problems.append("%s should be %s, got %s"
                            % (key, expected, type(value).__name__))
            continue
        if expected == "string" and isinstance(rule.get("enum"), list):
            if value not in rule["enum"]:
                problems.append("%s must be one of %s" % (key, rule["enum"]))
                continue
        clean_args[key] = value
    return {"ok": True, "arguments": clean_args, "problems": problems,
            "required": required, "provided": sorted(given),
            "verdict": "valid call" if not problems else "%d problem(s)" % len(problems)}


# =========================================================================== #
# api-codegen
# =========================================================================== #
def _spec_paths(spec: Dict[str, Any]) -> List[str]:
    paths = spec.get("paths")
    if isinstance(paths, dict):
        return sorted(paths)
    return []


def _spec_version(spec: Dict[str, Any]) -> str:
    if isinstance(spec.get("openapi"), str):
        return "openapi " + rb.clean(spec["openapi"], 20)
    if isinstance(spec.get("swagger"), str):
        return "swagger " + rb.clean(spec["swagger"], 20)
    if isinstance(spec.get("asyncapi"), str):
        return "asyncapi " + rb.clean(spec["asyncapi"], 20)
    return "unknown"


def spec_parse(document: Any = None, kind: str = "auto") -> Dict[str, Any]:
    """Parse and validate an OpenAPI / AsyncAPI / GraphQL-ish spec (no network)."""
    doc = _as_dict(document)
    if not doc:
        return _missing("spec", {"openapi": "3.0.3", "info": {"title": "Demo", "version": "1.0"},
                                 "paths": {"/pets": {"get": {"operationId": "listPets"}}}})
    hinted = rb.clean(kind or "auto", 20).lower()
    version = _spec_version(doc)
    if version.startswith("openapi"):
        flavour = "openapi"
    elif version.startswith("swagger"):
        flavour = "swagger"
    elif version.startswith("asyncapi"):
        flavour = "asyncapi"
    elif "type Query" in json.dumps(doc)[:5000] or "graphql" in json.dumps(doc)[:2000].lower():
        flavour = "graphql"
    else:
        flavour = "unknown"
    if hinted != "auto":
        flavour = hinted
    problems = []
    info = doc.get("info") if isinstance(doc.get("info"), dict) else {}
    if not info.get("title"):
        problems.append("missing info.title")
    if not info.get("version"):
        problems.append("missing info.version")
    paths = _spec_paths(doc)
    operation_ids: List[str] = []
    for path in paths:
        item = doc["paths"].get(path)
        if not isinstance(item, dict):
            problems.append("%s is not an object" % path)
            continue
        for method, op in item.items():
            if method.lower() in ("get", "post", "put", "patch", "delete", "head", "options"):
                if isinstance(op, dict) and op.get("operationId"):
                    operation_ids.append(rb.clean(op["operationId"], 80))
    if paths and not operation_ids:
        problems.append("no operationId on any path (codegen will invent names)")
    servers = _as_list(doc.get("servers"))
    return {"ok": True, "flavor": flavour, "version": version,
            "title": rb.clean(info.get("title") or "", 120),
            "spec_version": rb.clean(info.get("version") or "", 40),
            "paths": len(paths), "operations": len(operation_ids),
            "operations_with_ids": operation_ids[:20],
            "servers": len(servers), "problems": problems,
            "verdict": "valid spec" if not problems else "%d problem(s)" % len(problems)}


def codegen_plan_adv(document: Any = None, languages: Any = None,
                     generators: Any = None) -> Dict[str, Any]:
    """Plan client/server generation from a spec, per language, with trade-offs."""
    doc = _as_dict(document)
    if not doc:
        return _missing("spec", {"openapi": "3.0.3", "paths": {"/pets": {"get": {}}}})
    langs = [rb.clean(l, 30).lower() for l in _as_list(languages) if rb.clean(l, 30)]
    if not langs:
        langs = ["python", "typescript"]
    gen_list = [rb.clean(g, 60) for g in _as_list(generators) if rb.clean(g, 60)]
    parsed = spec_parse(doc)
    catalogue = {
        "python": {"tool": "openapi-python-client", "style": "typed client + models",
                   "strength": "great types, regenerating replaces the package"},
        "typescript": {"tool": "openapi-typescript", "style": "types only, no runtime",
                       "strength": "zero runtime cost; pair with fetch"},
        "go": {"tool": "oapi-codegen", "style": "server interfaces + client",
               "strength": "compile-time contract enforcement"},
        "java": {"tool": "openapi-generator", "style": "server stubs + client",
                 "strength": "mature, many frameworks"},
        "kotlin": {"tool": "Kiota", "style": "client only",
                   "strength": "Microsoft-maintained fluent client"},
        "rust": {"tool": "progenitor", "style": "typed client",
                 "strength": "strong types, async"},
        "csharp": {"tool": "Kiota", "style": "client",
                   "strength": "first-party SDK generator"},
    }
    plan = []
    for lang in langs:
        choice = catalogue.get(lang)
        if choice:
            plan.append({"language": lang, **choice,
                         "recommended": lang in ("python", "typescript")})
        else:
            plan.append({"language": lang, "tool": "openapi-generator",
                         "style": "generic", "recommended": False})
    order = ["1. freeze and version the spec",
             "2. generate models first (they are the contract)",
             "3. generate the client/server per language",
             "4. add a conformance test that hits every operation",
             "5. diff the spec in CI to catch breaking changes"]
    return {"ok": True, "spec": parsed.get("title") or "unnamed",
            "operations": parsed.get("operations", 0), "plan": plan,
            "custom_generators": gen_list, "order": order,
            "warnings": parsed.get("problems", []),
            "verdict": "plan ready" if not parsed.get("problems") else "fix the spec first"}


def _op_signatures(doc: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    """Map `METHOD /path` -> {params, required, responses} for diffing."""
    out: Dict[str, Dict[str, Any]] = {}
    paths = doc.get("paths")
    if not isinstance(paths, dict):
        return out
    for path, item in paths.items():
        if not isinstance(item, dict):
            continue
        for method, op in item.items():
            if method.lower() not in ("get", "post", "put", "patch", "delete",
                                      "head", "options") or not isinstance(op, dict):
                continue
            params = []
            for param in _as_list(op.get("parameters")):
                if isinstance(param, dict) and param.get("name"):
                    params.append("%s:%s" % (rb.clean(param["name"], 60),
                                             rb.clean(param.get("in") or "query", 20)))
            body = op.get("requestBody")
            if isinstance(body, dict):
                params.append("body")
            responses = sorted(op.get("responses") or {})
            out["%s %s" % (method.upper(), path)] = {
                "params": sorted(params), "responses": responses,
                "operation_id": rb.clean(op.get("operationId") or "", 80),
            }
    return out


def spec_diff(old_spec: Any = None, new_spec: Any = None) -> Dict[str, Any]:
    """Structural diff between two API specs (added/removed/changed operations)."""
    old = _spec_paths(_as_dict(old_spec))
    new = _spec_paths(_as_dict(new_spec))
    if not old and not new:
        return _missing("old_spec and new_spec",
                        {"old_spec": {"paths": {"/a": {"get": {}}}},
                         "new_spec": {"paths": {"/a": {"get": {}}, "/b": {"get": {}}}}})
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    return {"ok": True, "added": added, "removed": removed,
            "kept": sorted(set(old) & set(new)),
            "counts": {"added": len(added), "removed": len(removed),
                       "kept": len(set(old) & set(new))},
            "verdict": ("no path changes" if not added and not removed
                        else "%d added, %d removed" % (len(added), len(removed)))}


def breaking_change_check(old_spec: Any = None, new_spec: Any = None) -> Dict[str, Any]:
    """Classify spec changes as breaking / compatible for existing clients."""
    old_doc = _as_dict(old_spec)
    new_doc = _as_dict(new_spec)
    if not old_doc or not new_doc:
        return _missing("old_spec and new_spec",
                        {"old_spec": {"paths": {"/pets": {"get": {"parameters": [
                            {"name": "limit", "in": "query", "required": True}]}}}},
                         "new_spec": {"paths": {"/pets": {"get": {"parameters": []}}}}})
    before = _op_signatures(old_doc)
    after = _op_signatures(new_doc)
    breaking, compatible = [], []
    for key, old_op in before.items():
        new_op = after.get(key)
        if new_op is None:
            breaking.append({"change": "operation removed", "operation": key})
            continue
        gone = sorted(set(old_op["params"]) - set(new_op["params"]))
        if gone:
            breaking.append({"change": "parameter removed", "operation": key,
                             "detail": gone})
        extra = sorted(set(new_op["params"]) - set(old_op["params"]))
        if extra:
            breaking.append({"change": "parameter added (may be required)",
                             "operation": key, "detail": extra})
        if old_op["operation_id"] and old_op["operation_id"] != new_op["operation_id"]:
            breaking.append({"change": "operationId renamed", "operation": key})
        dropped = sorted(set(old_op["responses"]) - set(new_op["responses"]))
        if dropped:
            breaking.append({"change": "response code removed", "operation": key,
                             "detail": dropped})
        if not (gone or extra or dropped):
            compatible.append(key)
    for key in sorted(set(after) - set(before)):
        # Report the PATH for an added operation, so the diff reads like the spec.
        compatible.append(key.split(" ", 1)[1] if " " in key else key)
    return {"ok": True, "breaking": breaking, "compatible": compatible,
            "breaking_count": len(breaking),
            "verdict": ("BREAKING: major version bump required" if breaking
                        else "compatible: minor/patch is safe")}


__all__ = [
    "mcp_config", "mcp_route", "mcp_capability_check", "mcp_gateway_plan",
    "mcp_tool_surface", "mcp_risk_review", "mcp_args_plan",
    "spec_parse", "codegen_plan_adv", "breaking_change_check", "spec_diff",
]
