# AutoGen Layer — `brain/autogen_layer.py`

Native, **stdlib-only** port of [microsoft/autogen](https://github.com/microsoft/autogen)
(MIT code license — upstream archived). Repo #17 in the 54-repo native queue.
No `autogen` / `pyautogen` package, no network, no API key — every LLM call is an
**injectable** `llm_fn`.

## Why a port

Upstream AutoGen needs a model endpoint (OpenAI/Azure) and a pip install. OKTIMAS
runs offline, so the *conversation framework* itself is re-implemented: agents,
reply pipelines, group chat, termination conditions, code execution and function
calling all work with zero dependencies. The model is a plug-in.

## Import

```python
from brain.autogen_layer import (
    ConversableAgent, AssistantAgent, UserProxyAgent,
    GroupChat, GroupChatManager, ChatResult,
    MaxMessageTermination, TextMentionTermination, StopMessageTermination,
    HandoffTermination, TimeoutTermination, AndTermination, OrTermination,
    termination_from_dict, extract_code_blocks, CodeBlock,
    LocalCommandLineCodeExecutor,
    create_agent, get_agent, list_agents, remove_agent, register_agent,
    stats, check_view, audit_tail, verify_audit, reset,
    tool_autogen, handle_autogen_command, autogen_get_info, demo, bench,
)
```

## Quick start

```python
from brain.autogen_layer import create_agent

assistant = create_agent("assistant", role="assistant",
                         llm_fn=lambda msgs, sender=None, agent=None:
                             "Done. TERMINATE")
user = create_agent("user_proxy", role="user_proxy", human_input_mode="NEVER")

result = user.initiate_chat(assistant, "Summarise the repo queue",
                            max_turns=6, summary_method="last_message")
print(result.summary, result.termination_reasons)
```

`tool_autogen` is the registry surface (`TOOLS["autogen"]`) and
`handle_autogen_command("autogen ...")` is the chat route (`autogen` /
`autogen_layer`).

## Reply pipeline (`generate_reply`)

Order (first non-`None` wins), each stage skippable via `exclude=`:

1. **human input** — `human_input_mode` = `ALWAYS` | `TERMINATE` | `NEVER`,
   uses `llm_config["input_fn"]` or `agent.input_fn` (never blocks a CLI).
2. **code execution** — fenced blocks in the last message, when
   `code_execution_config` is set (`True` or `{"work_dir":..., "timeout":...}`).
3. **function calls** — `function_call` / `tool_calls` on the last message,
   dispatched through `function_map` (`register_function`).
4. **llm** — `llm_config["llm_fn"](messages, sender=..., agent=...)`, may return
   `str` or a full message dict.
5. **default auto reply** — `default_auto_reply` string or callable.

Guards: `max_consecutive_auto_reply` per chat, `is_termination_msg`, hooks
`before_reply` / `after_reply` / `before_send` / `after_send`.

## Termination conditions

Composable callables over the message list:

| Class | Fires when |
|---|---|
| `MaxMessageTermination(n)` | `len(messages) >= n` |
| `TextMentionTermination(text)` | token appears in the last message |
| `StopMessageTermination()` | `TERMINATE` in content |
| `HandoffTermination(target)` | handoff to `target` requested |
| `TimeoutTermination(seconds)` | wall-clock budget exhausted |
| `AndTermination([...])` / `OrTermination([...])` | all / any child |

`termination_from_dict({"name": "max_message", "max_messages": 5})` rebuilds
them from JSON; unknown names return `None` instead of raising.

## Group chat

```python
gc = GroupChat(agents=[a, b, c], max_round=8,
               speaker_selection_method="auto",
               allow_repeat_speaker=True)
mgr = GroupChatManager(groupchat=gc)
res = mgr.run_chat(messages=[{"role": "user", "content": "start"}], max_turns=8)
```

Speaker selection: `select_speaker_func` → injected `selector` → round-robin.
`max_round`, `admin_name`, `to_dict()` for persistence/tracing.

## Code execution — safety

`LocalCommandLineCodeExecutor` shells out in a **subprocess** with:

- language allow-list (`python`, `bash`, `sh`, `javascript`; anything else is
  refused with `error="disallowed"`, never executed),
- hard `timeout` (default 30 s) → `error="timeout"`,
- captured stdout+stderr capped at `MAX_CODE_OUTPUT`,
- per-executor `work_dir` (temp dir by default), `to_dict()` run counters.

Isolation is *process + timeout + allow-list*, **not** a container. Don't feed it
untrusted code on a machine with secrets — same caveat as upstream's local
executor, minus Docker support.

## Persistence & audit

- State: `OKTIMAS_AUTOGEN_STATE` (default `memory/autogen_state.json`) — agents,
  functions, conversations, stats. Atomic write via temp-file + replace.
- Audit: `OKTIMAS_AUTOGEN_AUDIT` (default `memory/autogen_audit.jsonl`) —
  hash-chained, redacted JSONL (`prev` + `hash` per line),
  `verify_audit()` → `{ok, entries, broken}`.

## Tool surface

```
autogen: check | stats | agents | create_agent <name> [role] | remove_agent <name>
         chat <a> <b> <message> | functions [agent] | register_fn [agent]
         exec <code> | terminate | demo | bench [n] | audit [n] | verify | reset
```

`tool_autogen(op=..., ...)` returns text; never raises. The legacy thin adapter
stays reachable as `TOOLS["autogen_adapter"]` (`brain/autogen_integration.py`).

## Honest parity notes

- Model calls: injectable only — no bundled client, no token accounting from a
  real API (cost dict exists, stays zero unless filled).
- Docker / container code execution: **not** ported (subprocess only).
- Distributed runtime (`autogen-ext` gRPC workers), A2A, agentchat teams
  (`RoundRobinGroupChat`, `SelectorGroupChat`, swarm/handoff teams): not ported;
  group chat + handoff termination cover the core patterns.
- Teaching/cache/seeding of LLM replies: not ported.
- `human_input_mode="ALWAYS"` without an `input_fn` yields no reply rather than
  prompting stdin — deliberate, so automated routes don't hang.

## Env vars

| Var | Default | Purpose |
|---|---|---|
| `OKTIMAS_AUTOGEN_STATE` | `memory/autogen_state.json` | agents/functions/conversations |
| `OKTIMAS_AUTOGEN_AUDIT` | `memory/autogen_audit.jsonl` | hash-chained audit log |

## Tests

`python -B -m unittest tests.test_autogen_layer` — covers termination
composition, reply pipeline stages, send/initiate/nested chat, group chat
selection, code executor guards, store+audit chain and the tool/command router.

## Provenance

`external/autogen/LICENSE` (MIT, verbatim `LICENSE-CODE`) +
`external/autogen/ORIGIN.md`.
