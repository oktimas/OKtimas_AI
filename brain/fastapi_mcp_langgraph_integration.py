# -*- coding: utf-8 -*-
"""FastAPI + MCP + LangGraph template — native service + scaffold integration.

Upstream : https://github.com/NicholasGoh/fastapi-mcp-langgraph-template
License  : MIT — notice kept at
           ``integrations/fastapi-mcp-langgraph-template/template/LICENSE``.
Vendored : full template snapshot in
           ``integrations/fastapi-mcp-langgraph-template/template/`` and the
           reference clone in ``external/fastapi-mcp-langgraph/src/``.

What OKTIMAS gets
-----------------
A **native runnable implementation** of the template's architecture on
OKTIMAS's own local stack (no Postgres/Supabase/Langfuse/Docker required):

* ``create_app()`` — FastAPI service with the template's routers:
  ``GET /v1/llms`` (OKTIMAS provider health ledger, read from
  ``brain/llm_health.json`` — no keys printed), ``GET /v1/mcps`` +
  ``/v1/mcps/local/tools`` + ``POST /v1/mcps/local/call`` (real MCP server
  tools), ``POST /v1/chat/agent`` + ``GET /v1/chat/agent/stream`` (LangGraph
  agent with real ``ToolNode`` loop and SQLite checkpointing), and
  ``GET/DELETE /v1/checkpoints`` (LangGraph ``SqliteSaver`` threads).
* ``create_mcp_server()`` — real MCP server using the installed ``mcp`` 2.x
  ``MCPServer`` (the template's FastMCP was renamed upstream); exposes ``add``
  tool + ``greeting://{name}`` resource exactly like ``backend/shared_mcp``.
* ``build_graph()`` — LangGraph ``StateGraph`` mirroring the template's
  ``agent_node`` + ``ToolNode`` + ``tools_condition`` topology.  Default LLM
  is an offline deterministic planner (can call ``add``); any callable
  ``llm(messages) -> AIMessage | str`` can be injected (OKTIMAS router, fake
  model in tests, etc.).
* ``run_chat()`` / ``list_checkpoints()`` — persisted conversations via
  LangGraph ``SqliteSaver`` at ``data/fml_checkpoints.sqlite3``.
* ``scaffold(target)`` — materialises the upstream template for a new project
  (approval-gated, path-guarded).
* ``validate_template()`` — checks + compiles every vendored template .py.

Tool ``fastapi_mcp_langgraph`` (registry params: op, target, query, thread_id,
force, approved):
  info | validate | routes | llm_list | mcp_tools | chat | checkpoints |
  scaffold (approved) | clear_checkpoints (approved)

Run the service locally::

    python -m uvicorn brain.fastapi_mcp_langgraph_integration:create_app --factory --port 8100
"""
from __future__ import annotations

import asyncio
import concurrent.futures
import json
import os
import re
import shutil
import sqlite3
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "https://github.com/NicholasGoh/fastapi-mcp-langgraph-template"
LICENSE = "MIT"
INTEGRATION_DIR = ROOT / "integrations" / "fastapi-mcp-langgraph-template"
TEMPLATE_DIR = INTEGRATION_DIR / "template"
DEFAULT_DB = ROOT / "data" / "fml_checkpoints.sqlite3"
OPS = ("info", "validate", "routes", "llm_list", "mcp_tools", "chat",
       "checkpoints", "scaffold", "clear_checkpoints")


def template_dir() -> Path:
    return Path(os.environ.get("OKTIMAS_FML_TEMPLATE") or TEMPLATE_DIR)


def db_path(override: Any = None) -> Path:
    value = override or os.environ.get("OKTIMAS_FML_DB") or DEFAULT_DB
    return Path(str(value))


def is_available() -> bool:
    return (template_dir() / "backend" / "api" / "main.py").is_file()


# --------------------------------------------------------------------------
# offline agent LLM (deterministic, no network) + default tools
# --------------------------------------------------------------------------
_ADD_RE = re.compile(r"(-?\d+)\s*(?:\+|plus|and)\s*(-?\d+)", re.IGNORECASE)


def offline_agent_llm(messages: List[Any]) -> Any:
    """Deterministic offline 'LLM' used when no model callable is injected.

    Understands simple ``add X and Y`` / ``X + Y`` requests and calls the real
    LangGraph ``add`` tool; otherwise echoes a short receipt.
    """
    from langchain_core.messages import AIMessage, ToolMessage

    last = messages[-1] if messages else None
    if isinstance(last, ToolMessage):
        return AIMessage(content="Result: %s" % (last.content,))
    text = str(getattr(last, "content", last) or "")
    lowered = text.lower()
    match = _ADD_RE.search(text)
    wants_add = any(word in lowered for word in ("add", "sum", "plus", "+")) or (
        " and " in lowered and match is not None
    )
    if match and wants_add:
        a, b = int(match.group(1)), int(match.group(2))
        return AIMessage(
            content="",
            tool_calls=[{"name": "add", "args": {"a": a, "b": b},
                         "id": "call_add_1", "type": "tool_call"}],
        )
    return AIMessage(content="OKTIMAS offline agent received: %s" % text[:500])


def default_graph_tools() -> List[Any]:
    from langchain_core.tools import tool

    @tool
    def add(a: int, b: int) -> int:
        """Add two numbers"""
        return int(a) + int(b)

    add.name = "add"
    return [add]


# --------------------------------------------------------------------------
# LangGraph agent (mirrors template orchestration.py topology)
# --------------------------------------------------------------------------
def build_graph(llm: Optional[Callable[[List[Any]], Any]] = None,
                tools: Optional[List[Any]] = None,
                checkpointer: Any = None,
                name: str = "oktimas_agent"):
    """Compile the LangGraph agent graph (agent <-> tools loop)."""
    from langchain_core.messages import AIMessage
    from langgraph.graph import END, START, MessagesState, StateGraph
    from langgraph.prebuilt import ToolNode, tools_condition

    llm_fn = llm or offline_agent_llm
    tool_list = list(tools) if tools is not None else default_graph_tools()

    def agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
        messages = state.get("messages") or []
        out = llm_fn(messages)
        if isinstance(out, str):
            out = AIMessage(content=out)
        return {"messages": [out]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_edge(START, "agent")
    if tool_list:
        builder.add_node("tools", ToolNode(tool_list))
        builder.add_conditional_edges("agent", tools_condition)
        builder.add_edge("tools", "agent")
    else:
        builder.add_edge("agent", END)
    return builder.compile(checkpointer=checkpointer, name=name)


def _tool_calls_of(messages: List[Any]) -> List[Dict[str, Any]]:
    calls: List[Dict[str, Any]] = []
    for msg in messages:
        for call in (getattr(msg, "tool_calls", None) or []):
            if isinstance(call, dict):
                calls.append({"name": call.get("name"), "args": call.get("args")})
    return calls


def run_chat(query: str, thread_id: str = "default",
             llm: Optional[Callable[[List[Any]], Any]] = None,
             db: Any = None) -> Dict[str, Any]:
    """Run one agent turn with SQLite checkpointing (sync)."""
    from langchain_core.messages import AIMessage, HumanMessage
    from langgraph.checkpoint.sqlite import SqliteSaver

    path = db_path(db)
    path.parent.mkdir(parents=True, exist_ok=True)
    with SqliteSaver.from_conn_string(str(path)) as saver:
        graph = build_graph(llm=llm, checkpointer=saver)
        config = {"configurable": {"thread_id": str(thread_id or "default")}}
        state = graph.invoke({"messages": [HumanMessage(content=str(query or ""))]},
                             config=config)
    messages = state.get("messages") or []
    answer = ""
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and str(getattr(msg, "content", "") or "").strip():
            answer = str(msg.content)
            break
    return {
        "ok": True,
        "thread_id": str(thread_id or "default"),
        "answer": answer,
        "message_count": len(messages),
        "tool_calls": _tool_calls_of(messages),
        "llm": "offline" if llm is None else getattr(llm, "__name__", "custom"),
        "db": str(path),
    }


def list_checkpoints(db: Any = None) -> Dict[str, Any]:
    """List checkpoint threads stored by LangGraph's SqliteSaver."""
    path = db_path(db)
    if not path.is_file():
        return {"ok": True, "db": str(path), "threads": [], "count": 0}
    threads: List[str] = []
    checkpoints = 0
    try:
        conn = sqlite3.connect(str(path))
        try:
            tables = {row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            if "checkpoints" in tables:
                checkpoints = int(conn.execute(
                    "SELECT COUNT(*) FROM checkpoints").fetchone()[0])
                threads = [row[0] for row in conn.execute(
                    "SELECT DISTINCT thread_id FROM checkpoints ORDER BY thread_id")]
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return {"ok": False, "db": str(path), "error": str(exc),
                "threads": [], "count": 0}
    return {"ok": True, "db": str(path), "threads": threads,
            "count": len(threads), "checkpoints": checkpoints}


def clear_checkpoints(approved: bool = False, db: Any = None) -> Dict[str, Any]:
    """Delete all LangGraph checkpoint rows (Tier 2 — needs approved=True)."""
    if not approved:
        return {"ok": False, "error": (
            "explicit approved=true required for clear_checkpoints "
            "(irreversible local checkpoint deletion)")}
    path = db_path(db)
    if not path.is_file():
        return {"ok": True, "deleted": 0, "db": str(path), "note": "no checkpoint db yet"}
    deleted = {}
    try:
        conn = sqlite3.connect(str(path))
        try:
            tables = {row[0] for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            for table in ("writes", "checkpoints"):
                if table in tables:
                    cur = conn.execute("DELETE FROM %s" % table)
                    deleted[table] = cur.rowcount
            conn.commit()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return {"ok": False, "error": str(exc)}
    return {"ok": True, "deleted": deleted, "db": str(path)}


# --------------------------------------------------------------------------
# MCP server (mcp 2.x MCPServer replacing template's FastMCP)
# --------------------------------------------------------------------------
def create_mcp_server(name: str = "OKTIMAS MCP"):
    """Build the template's local MCP server: ``add`` tool + greeting resource."""
    from mcp.server.mcpserver import MCPServer

    server = MCPServer(name)

    @server.tool()
    def add(a: int, b: int) -> int:
        """Add two numbers"""
        return int(a) + int(b)

    @server.resource("greeting://{name}")
    def get_greeting(name: str) -> str:
        """Get a personalized greeting"""
        return "Hello, %s!" % name

    return server


def _run_async(coro: Any) -> Any:
    try:
        return asyncio.run(coro)
    except RuntimeError:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, coro).result()


def mcp_tools_list() -> List[Dict[str, Any]]:
    server = create_mcp_server()

    async def _go():
        tools = await server.list_tools()
        out = []
        for t in tools:
            if hasattr(t, "model_dump"):
                data = t.model_dump(mode="json")
                out.append({
                    "name": data.get("name"),
                    "description": data.get("description"),
                    "input_schema": data.get("input_schema") or data.get("inputSchema") or {},
                })
            else:
                out.append({"name": getattr(t, "name", ""),
                            "description": getattr(t, "description", ""),
                            "input_schema": getattr(t, "input_schema", {}) or {}})
        return out

    return _run_async(_go())


def mcp_call_tool(tool_name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    server = create_mcp_server()
    allowed = {t["name"] for t in mcp_tools_list()}
    if tool_name not in allowed:
        return {"ok": False, "error": "unknown MCP tool '%s' (allowed: %s)" % (
            tool_name, ", ".join(sorted(allowed)))}

    async def _go():
        res = await server.call_tool(tool_name, dict(arguments or {}))
        text = ""
        try:
            text = res.content[0].text
        except Exception:  # noqa: BLE001
            text = str(res)
        return {"ok": not bool(getattr(res, "is_error", False)),
                "tool": tool_name, "text": text}

    try:
        return _run_async(_go())
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "tool": tool_name, "error": "%s: %s" % (
            type(exc).__name__, exc)}


# --------------------------------------------------------------------------
# LLM listing (OKTIMAS provider health — no keys, no import side effects)
# --------------------------------------------------------------------------
def llm_list() -> Dict[str, Any]:
    health_path = ROOT / "brain" / "llm_health.json"
    models: List[Dict[str, Any]] = [{
        "id": "oktimas-universal-llm",
        "provider": "OKTIMAS universal_llm router",
        "default": True,
        "note": "brain.universal_llm (existing keys, no new credentials)",
    }]
    try:
        health = json.loads(health_path.read_text(encoding="utf-8"))
        for provider, row in sorted(health.items()):
            models.append({
                "id": "provider:%s" % provider,
                "provider": provider,
                "default": False,
                "score": row.get("score"),
                "success": row.get("success"),
                "fail": row.get("fail"),
            })
    except Exception:  # noqa: BLE001 — optional ledger
        pass
    return {"ok": True, "default": "oktimas-universal-llm",
            "router": "brain.universal_llm", "count": len(models), "models": models}


def mcp_servers() -> List[Dict[str, Any]]:
    try:
        tools = [t["name"] for t in mcp_tools_list()]
    except Exception:  # noqa: BLE001
        tools = []
    return [{
        "name": "oktimas-local",
        "transport": "in-process",
        "description": "OKTIMAS native MCP server (FastMCP->MCPServer port of template shared_mcp)",
        "tools": tools,
    }]


# --------------------------------------------------------------------------
# FastAPI app (template routers, local-first)
# --------------------------------------------------------------------------
class ChatRequest(BaseModel):
    query: str
    thread_id: str = "default"


class McpCallRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any] = {}


def create_app(db: Any = None, llm: Optional[Callable[[List[Any]], Any]] = None):
    """Build the FastAPI service app (uvicorn factory compatible)."""
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.responses import StreamingResponse

    app = FastAPI(title="OKTIMAS FastAPI-MCP-LangGraph",
                  version="0.2.0-oktimas",
                  description="Native port of NicholasGoh/fastapi-mcp-langgraph-template (MIT)")
    state = {"db": db, "llm": llm}

    @app.get("/")
    def root():
        return {"service": "fastapi-mcp-langgraph", "ok": True,
                "upstream": UPSTREAM, "license": LICENSE,
                "docs": "/docs"}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/v1/llms")
    def get_llms():
        return llm_list()

    @app.get("/v1/mcps")
    def get_mcps():
        return {"ok": True, "servers": mcp_servers()}

    @app.get("/v1/mcps/local/tools")
    def get_mcp_tools():
        return {"ok": True, "tools": mcp_tools_list()}

    @app.post("/v1/mcps/local/call")
    def post_mcp_call(req: McpCallRequest):
        res = mcp_call_tool(req.tool_name, req.arguments)
        if not res.get("ok"):
            raise HTTPException(status_code=400, detail=res.get("error") or res)
        return res

    @app.post("/v1/chat/agent")
    def post_chat(req: ChatRequest):
        try:
            return run_chat(req.query, thread_id=req.thread_id,
                            llm=state["llm"], db=state["db"])
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(status_code=500, detail="%s: %s" % (type(exc).__name__, exc))

    @app.get("/v1/chat/agent/stream")
    def get_chat_stream(query: str = Query(...), thread_id: str = "default"):
        from langchain_core.messages import HumanMessage
        from langgraph.checkpoint.sqlite import SqliteSaver

        def _serialize(chunk: Any) -> Any:
            if isinstance(chunk, dict):
                out = {}
                for key, value in chunk.items():
                    if key == "messages" and isinstance(value, list):
                        out[key] = [{
                            "role": type(m).__name__,
                            "content": str(getattr(m, "content", "") or ""),
                            "tool_calls": _tool_calls_of([m]),
                        } for m in value]
                    else:
                        out[key] = _serialize(value)
                return out
            if isinstance(chunk, (list, tuple)):
                return [_serialize(v) for v in chunk]
            return str(chunk) if not isinstance(chunk, (str, int, float, bool, type(None))) else chunk

        def _gen():
            path = db_path(state["db"])
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                with SqliteSaver.from_conn_string(str(path)) as saver:
                    graph = build_graph(llm=state["llm"], checkpointer=saver)
                    config = {"configurable": {"thread_id": str(thread_id or "default")}}
                    for chunk in graph.stream(
                        {"messages": [HumanMessage(content=query)]},
                        config=config, stream_mode="updates",
                    ):
                        yield "data: " + json.dumps(_serialize(chunk), ensure_ascii=False) + "\n\n"
                yield "data: " + json.dumps({"done": True}) + "\n\n"
            except Exception as exc:  # noqa: BLE001
                yield "data: " + json.dumps({"error": "%s: %s" % (
                    type(exc).__name__, exc)}) + "\n\n"

        return StreamingResponse(_gen(), media_type="text/event-stream")

    @app.get("/v1/checkpoints")
    def get_checkpoints():
        return list_checkpoints(state["db"])

    @app.delete("/v1/checkpoints")
    def delete_checkpoints(confirm: bool = False):
        if not confirm:
            raise HTTPException(status_code=400,
                                detail="confirm=true query parameter required")
        return clear_checkpoints(approved=True, db=state["db"])

    return app


# --------------------------------------------------------------------------
# template validation + scaffold
# --------------------------------------------------------------------------
_REQUIRED_TEMPLATE_FILES = (
    "LICENSE", "README.md", "compose.yaml", "backend/api/main.py",
    "backend/mcp/main.py", "backend/shared_mcp/tools.py",
    "backend/api/core/agent/orchestration.py",
)


def validate_template() -> Dict[str, Any]:
    base = template_dir()
    missing = [rel for rel in _REQUIRED_TEMPLATE_FILES if not (base / rel).is_file()]
    py_files = 0
    errors: List[str] = []
    total_files = 0
    if base.is_dir():
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            total_files += 1
            if "__pycache__" in path.parts:
                continue
            if path.suffix == ".py":
                py_files += 1
                try:
                    compile(path.read_text(encoding="utf-8", errors="replace"),
                            str(path), "exec")
                except SyntaxError as exc:
                    errors.append("%s: %s" % (path.relative_to(base), exc))
    return {
        "ok": not missing and not errors and base.is_dir(),
        "template_dir": str(base),
        "total_files": total_files,
        "python_files": py_files,
        "missing": missing,
        "syntax_errors": errors,
    }


def _is_dangerous_target(target: Path) -> bool:
    resolved = target.resolve()
    dangerous_roots = []
    if os.name == "nt":
        drive = Path(os.environ.get("SystemDrive", "C:") + "\\")
        dangerous_roots += [drive, drive / "Windows", drive / "Program Files",
                            drive / "Program Files (x86)", Path.home()]
    else:
        dangerous_roots += [Path("/"), Path("/usr"), Path("/etc"), Path.home()]
    for root in dangerous_roots:
        try:
            if resolved == root.resolve():
                return True
        except OSError:
            continue
    return False


def scaffold(target: str, force: bool = False, approved: bool = False) -> Dict[str, Any]:
    """Copy the vendored upstream template into ``target`` (Tier 2 gated)."""
    if not approved:
        return {"ok": False, "error": (
            "explicit approved=true required for scaffold (creates a new project "
            "tree on disk)")}
    tgt_text = str(target or "").strip()
    if not tgt_text:
        return {"ok": False, "error": "target directory is required"}
    raw = Path(tgt_text)
    if not raw.is_absolute():
        raw = ROOT / raw
    if ".." in raw.parts or _is_dangerous_target(raw):
        return {"ok": False, "error": "unsafe target path: %s" % raw}
    resolved = raw.resolve()
    src = template_dir().resolve()
    if resolved == ROOT.resolve() or src == resolved or src in resolved.parents:
        return {"ok": False, "error": "refusing to scaffold over OKTIMAS itself or the template"}
    if resolved.exists():
        if not resolved.is_dir():
            return {"ok": False, "error": "target exists and is not a directory"}
        if any(resolved.iterdir()) and not force:
            return {"ok": False, "error": (
                "target is not empty — pass force=true to overwrite (approved=true)")}
    copied = 0
    skipped = 0
    ignore_names = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache"}
    for path in src.rglob("*"):
        rel = path.relative_to(src)
        if any(part in ignore_names for part in rel.parts):
            skipped += 1
            continue
        dest = resolved / rel
        if path.is_dir():
            dest.mkdir(parents=True, exist_ok=True)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        copied += 1
    marker = {
        "generated_by": "OKTIMAS fastapi_mcp_langgraph_integration.scaffold",
        "upstream": UPSTREAM,
        "license": LICENSE,
        "template_dir": str(src),
    }
    (resolved / ".oktimas_scaffold.json").write_text(
        json.dumps(marker, indent=2), encoding="utf-8")
    return {"ok": True, "target": str(resolved), "files_copied": copied,
            "skipped": skipped, "marker": ".oktimas_scaffold.json"}


def routes_list() -> List[Dict[str, Any]]:
    app = create_app()
    out = []
    for route in app.routes:
        methods = sorted(getattr(route, "methods", []) or [])
        if not methods:
            continue
        out.append({"path": getattr(route, "path", ""), "methods": methods})
    return out


# --------------------------------------------------------------------------
# tool dispatcher
# --------------------------------------------------------------------------
def fml_run(op: str = "info", *, target: str = "", query: str = "",
            thread_id: str = "default", force: Any = False,
            approved: bool = False) -> Dict[str, Any]:
    op = (op or "info").strip().lower()
    force = bool(force) if not isinstance(force, str) else force.strip().lower() in (
        "1", "true", "yes", "on")
    try:
        if op == "info":
            return {
                "ok": is_available(),
                "op": "info",
                "upstream": UPSTREAM,
                "license": LICENSE,
                "template_dir": str(template_dir()),
                "db": str(db_path()),
                "ops": list(OPS),
                "routes": [r["path"] for r in routes_list()],
                "requires": ["fastapi", "langgraph", "langchain-core", "mcp>=2"],
                "approval_required_for": ["scaffold", "clear_checkpoints"],
                "network": False,
            }
        if op == "validate":
            return validate_template()
        if op == "routes":
            return {"ok": True, "routes": routes_list()}
        if op == "llm_list":
            return llm_list()
        if op == "mcp_tools":
            return {"ok": True, "tools": mcp_tools_list()}
        if op == "chat":
            if not str(query or "").strip():
                return {"ok": False, "error": "query is required"}
            return run_chat(query, thread_id=thread_id or "default")
        if op == "checkpoints":
            return list_checkpoints()
        if op == "scaffold":
            return scaffold(target, force=force, approved=approved)
        if op == "clear_checkpoints":
            return clear_checkpoints(approved=approved)
        return {"ok": False, "error": "unknown op '%s' (allowed: %s)" % (
            op, ", ".join(OPS))}
    except Exception as exc:  # noqa: BLE001 — tool boundary stays honest
        return {"ok": False, "op": op, "error": "%s: %s" % (type(exc).__name__, exc)}


def tool_fml(op: str = "info", target: str = "", query: str = "",
             thread_id: str = "default", force: str = "",
             approved: bool = False) -> str:
    return json.dumps(fml_run(op, target=target, query=query, thread_id=thread_id,
                              force=force, approved=approved), ensure_ascii=False)


def tool_spec() -> Dict[str, Any]:
    return {
        "func": tool_fml,
        "desc": (
            "FastAPI + MCP + LangGraph template (NicholasGoh, MIT) — native "
            "local service + scaffold. Real FastAPI app (create_app) with "
            "/v1/llms, /v1/mcps, /v1/chat/agent (+SSE stream), /v1/checkpoints; "
            "real MCP server tools (add, greeting resource); LangGraph agent "
            "with ToolNode + SqliteSaver checkpoints. op: info | validate | "
            "routes | llm_list | mcp_tools | chat (query, thread_id) | "
            "checkpoints | scaffold (target, approved=true, optional force) | "
            "clear_checkpoints (approved=true)."
        ),
        "params": ["op", "target", "query", "thread_id", "force", "approved"],
    }


__all__ = [
    "ROOT", "UPSTREAM", "LICENSE", "OPS", "template_dir", "db_path",
    "is_available", "offline_agent_llm", "build_graph", "run_chat",
    "list_checkpoints", "clear_checkpoints", "create_mcp_server",
    "mcp_tools_list", "mcp_call_tool", "llm_list", "create_app",
    "validate_template", "scaffold", "routes_list", "fml_run", "tool_fml",
    "tool_spec",
]
