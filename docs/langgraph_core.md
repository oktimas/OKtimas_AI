# LangGraph Core Layer — repo #15 (MIT)

**Source:** https://github.com/langchain-ai/langgraph (`libs/langgraph`)
**License:** MIT (© 2024 LangChain, Inc.) — `external/langgraph/LICENSE` + ORIGIN.md
**Module:** `brain/langgraph_core.py` · **Tool:** `langgraph_core` ·
**Tests:** 17/17 OK

## Gap-check pehle
`brain/langgraph_integration.py` (optional SDK) aur `brain/langgraph_workflow.py`
(durable approval graph) pehle se hain. **Missing** tha stdlib-only generic graph
core. Ye module sirf wo gap bharti hai; SDK adapter aur approval workflow
alag hi rehte hain, with the compatibility fixes noted below.
SDK adapter `START` edges ko duplicate entry points ke baghair compile karta hai,
per-run checkpointer thread IDs deta hai, aur LangGraph versions ke mutabiq
`prompt` / legacy `state_modifier` parameter select karta hai.

## Kya aaya

| LangGraph | Native |
|---|---|
| `StateGraph` | nodes, `add_edge`, `add_conditional_edges`, START/END, reducers |
| `CompiledGraph` | `invoke`, `stream(values|updates)`, `get_state`, `update_state` |
| Checkpointer | thread-scoped JSON state (`put/get/list/clear`) |
| `interrupt()` + `Command(resume=...)` | pause + resume (sleep-walk past node) |
| `Send(target, arg)` | parallel fan-out with reducer merge |
| Subgraph as node | compiled graph ko node ki tarah call |
| `RetryPolicy` | attempts + exponential backoff |

## Commands

```
lgcore check | stats | graphs | demo <input> | stream <input>
lgcore interrupt_demo | threads | audit [n]
```

## Python API

```python
import operator
from brain import langgraph_core as G

g = G.StateGraph({"items": operator.add})
g.add_node("a", lambda s: {"items": [1]})
g.add_node("b", lambda s: {"items": [2]})
g.add_edge(G.START, "a"); g.add_edge("a", "b"); g.add_edge("b", G.END)
print(g.compile().invoke({"items": []}, {"thread_id": "t1"}))

# conditional edges
g.add_conditional_edges("b", lambda s: "end", {"end": G.END})

# interrupt + resume
c = G.interrupt_graph()
paused = c.invoke({"x": 1}, {"thread_id": "i"})
resumed = c.invoke(G.Command(resume=True), {"thread_id": "i"})
```

## Tool

```python
from brain.tool_registry import TOOLS
TOOLS["langgraph_core"]["func"]("demo", text="hello world", thread="t2")
TOOLS["langgraph_core"]["func"]("interrupt_demo", thread="t3")
```

## Config

| Env | Default |
|---|---|
| `OKTIMAS_LANGGRAPH_CORE_STATE` | `brain/data/langgraph_core_state.json` |
| `OKTIMAS_LANGGRAPH_CORE_AUDIT` | `brain/data/langgraph_core_audit.jsonl` |

## Safety
- Local-only, SDK/LLM/network nahi. Audit on invoke/interrupt (redacted).
- Caps: 100 graph steps, state capped by JSON file size.
- Unknown node / invalid spec clean errors.

## Limitations
- `stream` word/chunk-level hai, token-level nahi.
- Send fan-out sequential execute hoti hai (true async parallel nahi).
- Studio/Platform/LangSmith observability nahi.
- Resume "sleep-walk" semantics — interrupted node dobara nahi chalta.

## Verification
```
stub-runner se tests.test_langgraph_core -> 17/17 OK
tool `langgraph_core` + `lgcore` route registered
```
