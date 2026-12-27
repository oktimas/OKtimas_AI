# Agno Integration — OKTIMAS

## Overview
Agno (https://github.com/agno-agi/agno) — full-stack framework for building AI agents with memory, knowledge, and tools. Integrated as `brain/agno_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_agno_available()` — check if agno package is importable
- `create_agent(name, model, provider, instructions, tools, ...)` — create an Agno agent
- `create_memory(db_url)` — create a Memory instance
- `create_knowledge_base(vector_db, db_url, ...)` — create a Knowledge base
- `create_custom_tool(name, description, func, parameters)` — create a custom tool
- `agno_memory_add(text, namespace)` — add to OKTIMAS memory
- `agno_memory_search(query, namespace, k)` — search OKTIMAS memory
- `agno_get_info()` — discovery metadata

## Usage
```python
from brain.agno_integration import (
    is_agno_available, create_agent, create_memory,
    create_knowledge_base, create_custom_tool,
    agno_memory_add, agno_memory_search, agno_get_info,
)
info = agno_get_info()
agent = create_agent("assistant", model="gpt-4o", provider="openai")
agno_memory_add("Agno agent created", namespace="agno")
```

## Tests
`python -m unittest tests.test_agno_integration -v`

## Attribution
Native OKTIMAS wrapper around Agno concepts. Original framework under MIT license.