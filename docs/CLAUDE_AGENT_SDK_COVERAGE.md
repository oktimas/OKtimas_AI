# Claude Agent SDK Integration — Full Coverage Report

> Repos: [claude-agent-sdk-typescript](https://github.com/anthropics/claude-agent-sdk-typescript), [claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python), [langgraph](https://github.com/langchain-ai/langgraph)
> Wave 2-4: 2026-10-28 | Wave 5 (rewind + LangGraph parallel/durable): 2026-10-28 | Tests: 368 passed

## ✅ Implemented (Full SDK Coverage)

### Core Runtime
| SDK Feature | OKTIMAS | Notes |
|---|---|---|
| `query()` streaming | ✅ | `_query_sdk` — live chunks, partial messages |
| Structured output (`output_format`) | ✅ | `structured <prompt>` — JSON schema enforced |
| Hooks (`PreToolUse`) | ✅ | `_workspace_guard` — path/secret/escape deny |
| MCP server (in-process) | ✅ | 4 read-only Oktimas tools via `create_sdk_mcp_server` |
| MCP client + `get_mcp_status` | ✅ | diagnostics mein servers show |
| MCP reconnect | ✅ | `mcp reconnect oktimas` |
| **MCP toggle (Wave 2)** | ✅ | `mcp toggle oktimas on\|off` — live enable/disable |
| Subagents (`AgentDefinition`) | ✅ | project-researcher + project-reviewer |
| Skills | ✅ | 3 oktimas-workflows skills |
| Plugins (local) | ✅ | `brain/claude_agent_plugin` |
| Model switch (live) | ✅ | `model <task-id> \| <model>` |
| Fallback model | ✅ | `OKTIMAS_CLAUDE_FALLBACK_MODEL` |
| Effort control | ✅ | `OKTIMAS_CLAUDE_EFFORT` (low→max) |
| Interrupt (graceful) | ✅ | `stop <task-id>` → `client.interrupt()` |
| **Background stop-task (Wave 2)** | ✅ | `stop-task <id>` → `client.stop_task()` |
| Context usage | ✅ | `context <task-id>` + diagnostics |
| Cost/tokens/rate-limit tracking | ✅ | metadata footer mein sab |
| Permission denials reporting | ✅ | count + metadata |

### Sessions
| SDK Feature | OKTIMAS | Notes |
|---|---|---|
| `list_sessions` (+store) | ✅ | `sessions` |
| `get_session_info` | ✅ | `session info <uuid>` |
| `get_session_messages` | ✅ | `session messages <uuid> \| limit \| offset` |
| `list_subagents` | ✅ | `session subagents <uuid>` |
| `get_subagent_messages` | ✅ | `session subagent-messages <uuid> \| <agent-id>` |
| `rename_session` | ✅ | `session rename <uuid> \| <title>` |
| `tag_session` / untag | ✅ | `session tag/untag <uuid> \| <tag>` |
| `fork_session` (with message cutoff) | ✅ | `session fork <uuid> [\| <msg-uuid>] [\| title]` |
| `delete_session` | ✅ | `session delete <uuid>` |
| `SQLiteSessionStore` | ✅ | `OKTIMAS_CLAUDE_SESSION_STORE=1` mirror |
| **`import_session_to_store` (Wave 2)** | ✅ | `session import <uuid> [\| no-subagents] [\| batch]` — idempotent |

### Wave 2 New Commands
| Command | Kaam |
|---|---|
| `server info` | Session capabilities + account info + tools list |
| `permission default\|plan\|dontAsk` | Permission mode set (bypass/acceptEdits **permanently blocked** — read-only guarantee) |
| `stop-task <id>` | Background task kill (interrupt se alag — task-level) |
| `session import <uuid>` | Local transcript → SQLite store migrate (subagents toggle + batch size) |
| `mcp toggle oktimas on\|off` | MCP server live enable/disable |

### TodoWrite Tracking (Wave 2)
`_query_sdk` ab stream mein `TodoWrite` tool blocks capture karta hai:
- Live chunks: `[Todos: 1/3 done | abhi: Writing tests]`
- Outcome mein `todos` list (content/status/active_form)
- Progress percentage future dashboards ke liye

## 🔒 Safety Model (unchanged, non-negotiable)
- Writes/shell **hamesha blocked**: `disallowed_tools = [Write, Edit, MultiEdit, NotebookEdit, Bash]`
- Permission modes: sirf `default | plan | dontAsk` — bypass/acceptEdits reject
- `max_turns` + `max_budget_usd` har task par
- Workspace guard hook: secrets (`brain/.env`, `firebase_key.json`) + path escape deny
- API key redaction har error message mein

## Test Coverage
- `tests/test_claude_agent.py` — 39 tests (Wave2FeaturesTests: 6 naye)
- Full suite: **352 passed, 285 subtests passed**

## Wave 3 — claude-agent-sdk-python Deep Audit (2026-10-28)

Python feature ka har public API, ClaudeSDKClient method aur SessionStore protocol
method audited kiya. Jo missing tha, add kar diya:

| Wave 3 Addition | Command / Config | Kaam |
|---|---|---|
| **Session summaries** | `session summary` | Store ke folded summaries — fast list (SDK SessionStore protocol `list_session_summaries`) |
| **Store flush (WAL checkpoint)** | `session-store flush` | SQLite WAL → main DB (backup/copy se pehle zaroori) — SDK SessionStore protocol `flush()` |
| **Store summary format fix** | (internal) | SDK fast-path `first_prompt_locked` key support — ab `list_sessions_from_store` hamare store se sessions dhoond leta hai |
| **Thinking config** | `OKTIMAS_CLAUDE_THINKING=off\|low\|medium\|high\|ultrathink` | Extended thinking budget (`max_thinking_tokens` 0/4k/8k/16k/32k) — options mein inject |
| **Task budget guard** | `OKTIMAS_CLAUDE_TASK_BUDGET=<usd>` | Per-task cost cap (`task_budget` SDK option) — budget cross hote hi task rukta hai |
| **Store auto-flush on exit** | (automatic) | `atexit` par WAL checkpoint — crash par bhi transcript safe |

### ⚠️ Pehle "Reject", Ab **Approval-Gated ON** (Wave 4 — aapke feedback par)

Aapne sahi kaha: ye bhi tools hain. Ab sab 6 **added** hain — lekin har ek
Hassan ke explicit approval gate ke peeche (`trust` command):

| SDK Feature | Ab Kaise Kaam Karta Hai |
|---|---|
| `acceptEdits` | `trust accept_edits approve=yes` → Write/Edit/MultiEdit/NotebookEdit tools unlock (Bash phir bhi blocked) |
| `bypassPermissions` | `trust bypass_permissions approve=yes` → permission_mode=bypassPermissions, `permission bypassPermissions` command bhi chalti hai |
| `can_use_tool` callbacks | Grant ke baad SDK option path open — tools ka custom permission handler |
| Sandbox | `trust sandbox approve=yes` → SDK sandbox option inject |
| Custom executable | `trust custom_exec approve=yes` + `OKTIMAS_CLAUDE_EXEC=<path>` → path_to_claude_code_executable (file exist check lazmi) |
| Remote plugins | `trust remote_plugins approve=yes` + `OKTIMAS_CLAUDE_REMOTE_PLUGINS=path1;path2` → plugins list extend (local dirs only, network download kabhi nahi) |

**Gate commands:**
```
trust                        # status — kya granted hai
trust <feature> approve=yes  # grant do (persisted: brain/claude_agent_approvals.json)
trust <feature>              # single feature ka status
trust <feature> revoke=yes   # grant wapas lo
```

Bina grant: har blocked command **friendly gate message** deta hai (kya karna
hai, kaunsa command chalana hai) — silent fail nahi.

### Verified
- `session summary` — live test: "Salam plan banao" summary dikha ✅
- `session-store flush` — WAL checkpoint chala ✅ (disabled par sahi error)
- Full suite: **352 passed, 285 subtests** ✅

## Wave 5 — Python SDK Re-audit + LangGraph Deep Integration (2026-10-28)

### claude-agent-sdk-python (re-audit)
| Addition | Command | Kaam |
|---|---|---|
| **rewind_files** | `rewind <session-uuid> [\| tool-use-id] [\| user\|assistant\|all]` | File edits rollback checkpoint par (SDK ClaudeSDKClient.rewind_files) — `accept_edits` grant ke saath gated |

ClaudeSDKClient ke sab methods ab covered: connect/query/receive_response/interrupt/
set_model/set_permission_mode/get_context_usage/get_mcp_status/reconnect_mcp_server/
toggle_mcp_server/stop_task/get_server_info/**rewind_files**. Sessions ke sab
ops + store protocol (list/info/messages/fork/rename/tag/delete/import/
summaries/flush). Thinking + task_budget + TodoWrite + trust gate.

### LangGraph (v1.2.17) — pehli baar deep integration
| Addition | Command / API | Kaam |
|---|---|---|
| **RetryPolicy** | node-level (`record_decision`, max_attempts=3, exp backoff) | Transient DB errors par automatic retry — SDK native |
| **Send parallel fan-out** | `contract graph batch <id> approve\|reject [detail]` | SAARE pending steps ek graph run mein parallel process (blanket decision ke baad) |
| **Reducer state** | `_BatchState` (Annotated operator.add) | Parallel branches ka concurrent state update safe |
| **Thread-safe runtime** | `TaskRuntime._lock` (RLock) | Parallel nodes ka contracts.json save atomic |
| Durability | SqliteSaver checkpoints (batch thread alag: `contract-batch:<id>`) | Crash ke baad bhi batch state recoverable |

Pehle se used (pehle waves): StateGraph, interrupt/Command human-approval,
SqliteSaver, conditional edges — ContractWorkflow.

### Verified
- Batch approve: 3 steps → 1 run → 3/3 done ✅ (reject path bhi)
- RetryPolicy node compile ✅ | rewind gate ✅
- Full suite: **368 passed, 285 subtests** ✅
