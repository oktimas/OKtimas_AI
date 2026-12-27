# CrewAI Layer — `brain/crewai_layer.py`

Native, **stdlib-only** port of [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI)
(MIT code license). Repo #18 in the 54-repo native queue. No `crewai` package,
no network, no API key — the model is an **injectable** `llm=` callable.

## Why a port

Upstream CrewAI needs `pip install crewai` plus a model endpoint, and it ships
Crews (role-playing teams) and Flows (event-driven orchestration) on top of
LangChain. OKTIMAS runs offline, so both surfaces are re-implemented from the
documented concepts: agents, tasks, sequential/hierarchical process,
delegation, guardrails, tools, memory, knowledge, flows, routers and output
converters all work with zero dependencies.

`brain/crewai_integration.py` stays as the legacy thin adapter and is
registered as tool `crewai_adapter`; the native layer owns tool `crewai`.

## Import

```python
from brain.crewai_layer import (
    Agent, Task, Crew, TaskOutput, CrewOutput, CrewError,
    Flow, FlowState, FlowError, ResearchFlow,
    start, listen, router, trigger_condition, persist,
    BaseTool, tool, CalculatorTool, FileReadTool,
    DirectoryListTool, JsonExtractTool, BUILTIN_TOOLS,
    TextKnowledgeSource, TextFileKnowledgeSource,
    ShortTermMemory, LongTermMemory, EntityMemory,
    create_agent, get_agent, list_agents, remove_agent,
    build_crew, run_crew, task_from_spec,
    stats, check_view, memory_stats, memory_reset,
    audit_tail, verify_audit, reset,
    tool_crewai, handle_crewai_command, crewai_get_info, demo, bench,
)
```

## Quick start

```python
from brain.crewai_layer import Agent, Task, Crew

researcher = Agent(role="Researcher", goal="Collect verified facts",
                   tools=["calculator"])
writer = Agent(role="Writer", goal="Turn facts into a short brief")

t1 = Task(description="List 3 verified facts about {project}",
          expected_output="3 bullets", agent=researcher)
t2 = Task(description="Write a 2-line brief from the facts",
          expected_output="2 lines", agent=writer, context=[t1])

out = Crew(agents=[researcher, writer], tasks=[t1, t2],
           name="brief-crew").kickoff({"project": "OKTIMAS"})
print(out.raw)                 # last task output
print(out.tasks_output[0].raw) # per-task output
print(out.token_usage)         # prompt/completion/total estimates
```

Without `llm=` every agent produces a deterministic house deliverable, so
pipelines, tests and offline demos run with no model at all. Inject a model
with any of these signatures:

```python
Agent(role="Writer", llm=lambda prompt: "...")                 # 1 arg
Agent(role="Writer", llm=lambda prompt, agent: "...")           # 2 args
Agent(role="Writer", llm=lambda prompt, agent, task: "...")     # 3 args
```

## Process

| Process | Behaviour |
|---|---|
| `sequential` (default) | tasks run in order; `context=[...]` injects earlier outputs; `async_execution=True` tasks run in a thread pool |
| `hierarchical` | a manager agent plans `task -> agent` assignments (`manager_llm`), every assignment is logged in `crew.delegations`, and the manager writes a final `manager_summary` |
| anything else | falls back to `sequential` |

`kickoff(inputs)` interpolates `{placeholders}` in task descriptions and runs
`before_kickoff_callbacks` / `after_kickoff_callbacks`.
`kickoff_for_each([...])` runs the crew once per input dict.

`crew.usage_metrics()` returns prompt/completion/total token estimates, task
count, successful tasks and delegation count.

## Delegation

An agent with `allow_delegation=True` can hand a sub-task to a coworker by
returning:

```
DELEGATE: <coworker name or role> :: <sub-task>
```

The crew resolves the coworker, executes the sub-task, records the delegation
in `crew.delegations`, and feeds the result back as the agent output. Unknown
coworkers, empty sub-tasks and `allow_delegation=False` produce an explicit
`delegation failed/ignored` note instead of a silent drop.

## Guardrails

```python
def must_cite(probe):          # probe is a TaskOutput
    return ("Sources:" in probe.raw, "add a Sources section")

Task(description="brief", guardrail=must_cite, guardrail_max_retries=2)
```

Accepted returns: `(ok, feedback)`, `bool`, a non-empty string (treated as
rejection feedback), or `None` (pass). A guardrail exception counts as a
failure with the error text as feedback. Feedback is appended to the next
attempt's prompt for up to `guardrail_max_retries` retries.

## Tools

```python
@tool("normalise", "lowercase + strip")
def normalise(text):
    return text.strip().lower()

BaseTool(name="add", func=lambda a, b: a + b, args=["a", "b"])
```

Built-ins (`BUILTIN_TOOLS`, always available offline):

| Tool | Purpose |
|---|---|
| `calculator` | AST-safe arithmetic; rejects names/calls and oversized powers |
| `file_read` | read a UTF-8 file **inside the project tree** only |
| `directory_list` | list a project directory |
| `json_extract` | dotted key path into a JSON string |

Agents call tools in two ways: directly (`agent.run_tool("calculator", ["2+2"])`)
or by emitting `TOOL: calculator | 2+2` from the model reply — the layer runs up
to three directives and appends `TOOL <name> -> <result>` to the output.

## Memory and knowledge

- `ShortTermMemory` — in-process, ephemeral (CrewAI short-term memory)
- `LongTermMemory` — JSON persisted under `brain/data/crewai_memory/`
- `EntityMemory` — capitalised-entity extraction with per-entity facts
- retrieval is local bag-of-words cosine (no embeddings, no network)

`Agent(memory=True)` recalls from all three into the prompt and writes each
deliverable back. `TextKnowledgeSource("...")` / `TextFileKnowledgeSource(path)`
add cosine-retrieved context chunks.

## Outputs

| Field | Result |
|---|---|
| `task.output_json={"score": None}` | `json_dict` keeps only those keys |
| `task.output_json=SomeDataclass` | keys from its `__annotations__` |
| `task.output_file="out/task.txt"` | raw text written to disk |
| no spec | `TaskOutput.raw` only |

`CrewOutput.raw` is the **last** task output; `tasks_output` keeps all of them,
and `CrewOutput.json_dict` mirrors the last task's JSON.

## Flows

```python
from brain.crewai_layer import Flow, start, listen, router, trigger_condition

class ResearchFlow(Flow):
    @start
    def plan(self):
        self.state.topic = self.state.get("topic") or "OKTIMAS"

    @listen("plan")
    def research(self):
        self.state.facts = ["a", "b"]

    @router
    @trigger_condition("research")
    def choose(self):
        return "report" if self.state.facts else "revise"

    def report(self):
        return "done"
```

`Flow.kickoff(inputs)` copies inputs into `FlowState` and runs: every `@start`
method, then the first eligible `@listen` method, then routers (their return
value names the next method(s)). Guards: max steps, no re-execution, router
targets that do not exist are skipped. `persist=True` (or `@persist`) saves
state JSON so the next run resumes it. `flow.plot()` returns nodes/edges.

## Persistence and audit

- agents: `brain/data/crewai_state.json` (`OKTIMAS_CREWAI_STATE` to override)
- long-term/entity memory: `brain/data/crewai_memory/` (`OKTIMAS_CREWAI_MEMORY`)
- audit: `brain/data/crewai_audit.jsonl` (`OKTIMAS_CREWAI_AUDIT`), written
  through `brain.super_guard.AuditLog` (hash-chained, redacted)
- `verify_audit()` walks the chain, `audit_tail(n)` shows recent entries

## CLI / router

```
crewai check | stats | agents | tools | demo | bench | audit | verify | reset
crewai create_agent <name> <role>      crewai remove <name>
crewai run <agents,csv> :: <task> ; <task>
crewai memory add <text>               crewai memory search <query>
crewai flow <topic>
```

`handle_crewai_command` is wired in `brain/master_brain.py`; the registry tool
`crewai` calls `tool_crewai` (lazy import). The pre-existing thin adapter is
still available as tool `crewai_adapter`.

## Safety

- no network, no API key, no `pip install`
- file tools are restricted to the project tree
- the calculator cannot call names, imports or build huge integers
- every kickoff/flow writes an audit entry; nothing destructive is exposed
- `MAX_AGENTS=64`, `MAX_TASKS=200`, prompt 60k chars, output 20k chars

## Tests

```bash
python -B tests/test_crewai_layer.py      # 216 contract tests
python -B -m unittest tests.test_crewai_layer
```

## Files

- `brain/crewai_layer.py` — the port (stdlib only)
- `brain/crewai_integration.py` — legacy adapter (tool `crewai_adapter`)
- `tests/test_crewai_layer.py`, `docs/crewai_layer.md`
- `external/crewai/{LICENSE,ORIGIN.md}` — MIT verification

## Known limits

- no pydantic models (`CrewOutput.pydantic` is `None`; use `json_dict`)
- no LangChain tool binding or upstream telemetry; `llm=` is the only model hook
- hierarchical planning depends on the injected manager LLM returning
  `<n> -> <agent>` lines; otherwise declared task agents are used
- async tasks share the process (threads), not separate sandboxes
