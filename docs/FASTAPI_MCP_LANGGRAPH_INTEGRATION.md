# FastAPI-MCP-LangGraph template integration — NicholasGoh/fastapi-mcp-langgraph-template

**Date:** 2026-12-25
**Upstream:** https://github.com/NicholasGoh/fastapi-mcp-langgraph-template
**License:** MIT — notice kept at
`integrations/fastapi-mcp-langgraph-template/template/LICENSE`.
**Version integrated:** main branch snapshot (repo tarball 82 KB, 42 files).

## What was integrated

| Piece | Where |
|---|---|
| Full template snapshot (vendored, tracked) | `integrations/fastapi-mcp-langgraph-template/template/` (backend/api, backend/mcp, backend/shared_mcp, compose, nginx, docs, envs) |
| Reference clone | `external/fastapi-mcp-langgraph/src/` (gitignored) |
| Native service + graph + scaffold module | `brain/fastapi_mcp_langgraph_integration.py` |
| Registry tool | `fastapi_mcp_langgraph` in `brain/tool_registry.py` |
| Checkpoint DB (runtime, gitignored) | `data/fml_checkpoints.sqlite3` (LangGraph `SqliteSaver`) |
| Tests | `tests/test_fastapi_mcp_langgraph_integration.py` (11 tests) |

The template's architecture (FastAPI routers + MCP tools + LangGraph
`StateGraph` agent with checkpointer) was re-implemented natively on OKTIMAS's
local stack — no Postgres/Supabase, Langfuse, nginx or Docker needed for it to
work.  The untouched upstream template is vendored so `scaffold` can generate
real projects from it.

## Native components

### 1. FastAPI service — `create_app()`

Run locally:

```
python -m uvicorn brain.fastapi_mcp_langgraph_integration:create_app --factory --port 8100
```

| route | what it does |
|---|---|
| `GET /` / `GET /health` | service info / health |
| `GET /v1/llms` | default OKTIMAS router model + provider rows read from `brain/llm_health.json` (no keys printed) |
| `GET /v1/mcps` | configured MCP servers (`oktimas-local`, in-process) |
| `GET /v1/mcps/local/tools` | real MCP `list_tools` → `add(a:int,b:int) -> int` |
| `POST /v1/mcps/local/call` | `{tool_name, arguments}` → runs the MCP tool, returns `text` |
| `POST /v1/chat/agent` | `{query, thread_id}` → LangGraph agent with persisted SQLite checkpoint → `answer`, `tool_calls`, `message_count` |
| `GET /v1/chat/agent/stream?query=&thread_id=` | Server-Sent Events stream (`data: {...}` chunks + `{"done":true}`) |
| `GET /v1/checkpoints` | thread IDs + counts from the SqliteSaver DB |
| `DELETE /v1/checkpoints?confirm=true` | clears checkpoint rows (400 without `confirm=true`) |

### 2. MCP server — `create_mcp_server()`

Port of `backend/shared_mcp/tools.py`. OKTIMAS has `mcp` **2.x**, where the
template's `FastMCP` was renamed **`MCPServer`** — the native server uses
`from mcp.server.mcpserver import MCPServer` and exposes the same surface:

* tool `add(a: int, b: int) -> int` — "Add two numbers"
* resource `greeting://{name}` → `Hello, <name>!`

(`mcp_tools_list()` / `mcp_call_tool()` are the in-process helpers used by the
service and the tool op.)

### 3. LangGraph agent — `build_graph()` / `run_chat()`

Mirrors `backend/api/core/agent/orchestration.py`:
`StateGraph(MessagesState)` → `agent` node → `tools_condition` → `ToolNode` →
back to `agent`, compiled with a checkpointer (`SqliteSaver` by default).

* Default LLM: `offline_agent_llm` — deterministic, no network; understands
  `add 2 and 3` / `4 + 6` and calls the real `add` tool through `ToolNode`,
  otherwise echoes a receipt.
* Any callable `llm(messages) -> AIMessage | str` can be injected via
  `create_app(llm=...)`, `run_chat(llm=...)`, or `build_graph(llm=...)`
  (e.g. bridge to OKTIMAS `universal_llm`).
* Persistence: `SqliteSaver.from_conn_string` at `data/fml_checkpoints.sqlite3`
  (override with `OKTIMAS_FML_DB`); `thread_id` keeps multi-turn history.

### 4. Template validation + scaffold

* `validate_template()` — required files present + every vendored `.py`
  compiles (15 python files, 42 total on 2026-12-25).
* `scaffold(target, force=False, approved=False)` — copies the vendored
  template to a new project dir, writes `.oktimas_scaffold.json` marker.
  Tier-2 approval-gated, refuses traversal / system / home / OKTIMAS root
  targets, refuses non-empty target without `force=true`.

## Tool: `fastapi_mcp_langgraph`

Params: `op, target, query, thread_id, force, approved`.

| op | approval | what it does |
|---|---|---|
| `info` | no | upstream/license/template dir/routes/ops |
| `validate` | no | template file + syntax validation |
| `routes` | no | FastAPI route table |
| `llm_list` | no | OKTIMAS provider list (health ledger) |
| `mcp_tools` | no | real MCP tools list |
| `chat` | no | run one offline LangGraph agent turn (persisted) |
| `checkpoints` | no | list checkpoint threads |
| `scaffold` | **yes** | materialise the template in `target` (+ optional `force`) |
| `clear_checkpoints` | **yes** | delete checkpoint rows (irreversible) |

## Verification (measured 2026-12-25)

* `python -X utf8 -m unittest tests.test_fastapi_mcp_langgraph_integration -v`
  → **11/11 PASS**
  - template vendored, MIT licence text present, 15 python files compile,
    42 files, `backend/api/core/agent/orchestration.py` + `compose.yaml` present
  - info/routes: `/v1/llms`, `/v1/chat/agent`, `/v1/checkpoints`,
    `/v1/mcps/local/call` present
  - real MCP server: `list_tools` → `[add]` with schema; `add(2,3)` → `"5"`;
    unknown tool rejected
  - `llm_list`: default `oktimas-universal-llm`, provider rows from health
    ledger, no key material in output
  - LangGraph offline tool loop: `"please add 2 and 3"` → answer `Result: 5`,
    `tool_calls == [{"name":"add","args":{"a":2,"b":3}}]`, persisted across a
    second turn on the same thread; custom LLM injection works; checkpoint
    list/clear (approval-gated) works
  - FastAPI `TestClient`: health, `/v1/llms`, `/v1/mcps`, MCP tools/call,
    `/v1/chat/agent` (`"4 + 6"` → `Result: 10`), `/v1/checkpoints`,
    DELETE 400 without confirm / 200 with confirm, SSE stream with `done:true`
  - scaffold: approval gate, traversal blocked, 40+ files copied, marker
    written, non-empty target blocked unless `force=true`
  - registry: `fastapi_mcp_langgraph` present, params complete,
    `run_tool("fastapi_mcp_langgraph", op="info")` → ok

## Dependencies (merged)

Already present in OKTIMAS env: `fastapi`, `langgraph`, `langchain-core`,
`mcp` (2.x), `pydantic`, `httpx`, `uvicorn`. No new pip installs needed; the
template's Postgres/Supabase/Langfuse/Docker extras are optional and live only
in the scaffolded upstream template (`uv sync` there if wanted).
`langchain-mcp-adapters` is **not** installed — the native service uses an
in-process MCP tool bridge instead; the scaffolded template's own `pyproject`
keeps the original deps.

## Limitations

* Native service is local-first: SQLite checkpoints instead of Postgres; no
  Langfuse tracing; no multi-server SSE MCP client (`langchain_mcp_adapters`
  absent) — the local MCP server is exercised in-process.
* Default chat LLM is offline/deterministic; inject a real LLM callable for
  general chat (e.g. `create_app(llm=lambda msgs: AIMessage(content=str(universal_llm.ask(...))))`).
* Upstream template uses `mcp` 1.x `FastMCP`; OKTIMAS's `mcp` 2.x requires
  `MCPServer` — the scaffolded upstream project pins its own deps in
  `backend/mcp/pyproject.toml` and is unchanged.

## Storage / clone

* Vendored template (tracked): `integrations/fastapi-mcp-langgraph-template/template/`
* Full clone: `external/fastapi-mcp-langgraph/src/`
* T: tarball copy queued for `T:/OKTIMAS_REPOS_STANDALONE/` when TeraBox mount
  is back (T: was unmounted on 2026-12-25).

*— 2026-12-25. ALLAH hamare saath hai.*
