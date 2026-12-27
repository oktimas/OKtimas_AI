# LangGraph Integration — OKTIMAS

## Overview
LangGraph (https://github.com/langchain-ai/langgraph) is now natively integrated into OKTIMAS.
It is not a loose copy — its core capabilities are exposed through `brain/langgraph_integration.py`
and registered in OKTIMAS's capability registry so the agent can discover and call them automatically.

## License
**MIT** (compatible with OKTIMAS). Original credits remain with LangChain / LangGraph.

## Where it lives
| File | Purpose |
|------|---------|
| `OKtimas_AI/brain/langgraph_integration.py` | Native LangGraph wrapper — all public functions |
| `OKtimas_AI/brain/langgraph_workflow.py` | Existing durable contract-approval DAG (unchanged) |
| `OKtimas_AI/tests/test_langgraph_integration.py` | 11 unit tests — all passing |
| `OKtimas_AI/brain/modules.json` | Capability registry — LangGraph caps added under "cognition" |

## New capabilities (native)
| Function | What it does |
|----------|--------------|
| `langgraph_create_react_agent(model, tools, ...)` | LLM-powered ReAct agent with tool use via LangGraph |
| `langgraph_tool_node(tools)` | Native LangGraph ToolNode for tool execution |
| `langgraph_interrupt_approval(contract_id, step, step_number, prompt)` | Human-in-the-loop approval interrupt inside a graph |
| `langgraph_sqlite_checkpointer(db_path)` | Durable SQLite state persistence for LangGraph |
| `langgraph_register_capability(name, module_key)` | Register a LangGraph capability in OKTIMAS registry |
| `create_state_graph(nodes, edges, entry_point)` | Custom state machine (existing, preserved) |
| `langgraph_workflow_run(state, nodes, edges, entry_point)` | Run a compiled graph (existing, preserved) |
| `langgraph_memory_add / langgraph_memory_search` | OKTIMAS memory bridge (existing, preserved) |
| `langgraph_get_info()` | Discovery metadata for registry |

## How to use
```python
from brain import langgraph_integration as lg

# Check availability
if lg.is_langgraph_available():
    info = lg.langgraph_get_info()
    print(info["capabilities"])

# Create a ReAct agent
agent = lg.langgraph_create_react_agent(model=my_llm, tools=my_tools)

# Human approval inside a graph
decision = lg.langgraph_interrupt_approval(
    contract_id="ct-123",
    step="Send email to client",
    step_number=2,
    prompt="Approve this step?",
)

# Durable checkpointer
cp = lg.langgraph_sqlite_checkpointer("brain/langgraph_checkpoints.sqlite3")

# Register capability
lg.langgraph_register_capability("my_langgraph_feature")
```

## Dependencies
`langgraph>=1.2.17,<2` is already in `OKtimas_AI/requirements.txt`. No new dependencies added.

## Tests
Run: `python -m pytest OKtimas_AI/tests/test_langgraph_integration.py -v`
Result: **11 passed**.

## Attribution
Original repository: https://github.com/langchain-ai/langgraph — MIT License.
Copyright LangChain, Inc.
