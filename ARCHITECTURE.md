
# OKTIMAS Architecture

```
┌─────────────────────────────────────────────┐
│                INTERFACES                   │
│  claude CLI · web_dashboard · scheduler     │
├─────────────────────────────────────────────┤
│                 COMPANY                     │
│  contract_* · employee_* · ledger · quality │
├─────────────────────────────────────────────┤
│                  BRAIN                      │
│  intent router · universal_llm · memory     │
│  langgraph_workflow · task_runtime          │
├─────────────────────────────────────────────┤
│                 PROVIDERS                   │
│  anthropic · openai · gemini · local        │
└─────────────────────────────────────────────┘
```

## Key Modules

| Module | Role |
|---|---|
| `brain/langgraph_workflow.py` | Contract approval DAG with interrupt + parallel batch |
| `brain/task_runtime.py` | Thread-safe task lifecycle (RLock) |
| `brain/universal_llm.py` | Multi-provider LLM facade |
| `tools/quality_gate.py` | Top-level standard enforcement |

## Data

- `data/contracts.json` — contract registry (atomic writes)
- `data/ledger.json` — money in/out
- `.oktimas-checkpoints/` — LangGraph SqliteSaver state

## Conventions

- Every public function: type hints + docstring
- No bare `except:` — always log or re-raise
- Tests live in `tests/` — full suite must stay green
