# Mastra Integration — OKTIMAS

## Overview
Mastra (https://github.com/mastra-ai/mastra) — TypeScript-first framework for building AI agents and workflows. Integrated as `brain/mastra_integration.py`.

## License
MIT/Apache 2.0 — compatible with OKTIMAS.

## Capabilities
- `is_mastra_available()` — check if Mastra (Node.js + npm package) is available
- `mastra_run_workflow(workflow_name, inputs)` — run a Mastra workflow
- `mastra_memory_add(text, namespace)` — add to OKTIMAS memory
- `mastra_memory_search(query, namespace, k)` — search OKTIMAS memory
- `mastra_get_info()` — discovery metadata

## Usage
```python
from brain.mastra_integration import (
    is_mastra_available, mastra_run_workflow,
    mastra_memory_add, mastra_memory_search, mastra_get_info,
)
info = mastra_get_info()
result = mastra_run_workflow("my_workflow", {"input": "hello"})
mastra_memory_add("Mastra workflow completed", namespace="mastra_projects")
```

## Tests
`python -m unittest tests.test_mastra_integration -v`

## Attribution
Native OKTIMAS wrapper around Mastra concepts. Original framework under MIT/Apache 2.0 license.