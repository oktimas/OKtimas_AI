# LangChain Integration — OKTIMAS

## Overview
LangChain (https://github.com/langchain-ai/langchain) is a framework for developing applications powered by language models. It provides chains, agents, tools, memory, and retrieval capabilities.

This integration brings LangChain's core capabilities natively into OKTIMAS as `brain/langchain_integration.py`.

## License
**MIT License** — compatible with OKTIMAS.
Original copyright: LangChain, Inc.
See `external/langchain/LICENSE` for the verbatim license text.

## Location
- Integration module: `brain/langchain_integration.py`
- Tests: `tests/test_langchain_integration.py`
- Registry: `brain/tool_registry.py` (lines 117-122)

## Capabilities
| Function | Description |
|---|---|
| `is_langchain_available()` | Check if LangChain package is installed |
| `create_conversation_chain(llm, prompt, **kwargs)` | Build an LCEL chain (or legacy `LLMChain`) |
| `create_agent(llm, tools, agent_type, task, **kwargs)` | Build a LangChain agent and optionally add enabled OKTIMAS task memory to its system prompt |
| `okta_prefix(task)` | Get enabled OKTIMAS memory context for a task |
| `langchain_memory_add(text, namespace)` | Add text to OKTIMAS memory layer via LangChain namespace |
| `langchain_memory_search(query, namespace, k)` | Search OKTIMAS memory layer via LangChain namespace |
| `langchain_get_info()` | Return discovery metadata for registry |

The memory bridge uses OKTIMAS's own memory layer and remains available even
when the optional LangChain package is absent. LangChain itself is constrained
to `>=1.0,<2` to match the project manifest and lock.

## Usage
```python
from brain.langchain_integration import (
    is_langchain_available,
    create_conversation_chain,
    create_agent,
    langchain_memory_add,
    langchain_memory_search,
    langchain_get_info,
)

# Check availability
if is_langchain_available():
    info = langchain_get_info()
    print(info["capabilities"])

# Add memory
langchain_memory_add("User prefers Urdu responses", namespace="user_prefs")

# Search memory
results = langchain_memory_search("Urdu", namespace="user_prefs", k=3)

# Create and invoke an LCEL chain (requires langchain installed)
# chain = create_conversation_chain(llm, "Reply to {input}")
# result = chain.invoke({"input": "Hello"})

# Optional task-specific Empire Kernel context (only when the kernel is enabled)
# agent = create_agent(llm, tools, task="Summarize this document")
```

## Registry Registration
In `brain/tool_registry.py`, LangChain is imported directly (not lazy-bound) and exposed via `_integration_dispatch` for `info | add | search` operations.

## Tests
Run: `python scripts/run_tests.py tests.test_langchain_integration`

Tests use fake models and do not call provider APIs. Adapter smoke tests skip
when LangChain is not installed; memory bridge tests run without it.

## Attribution
This integration wraps the upstream LangChain package without vendoring or
modifying its source. Its MIT license and attribution remain with the upstream
project.