# Pydantic AI Integration — OKTIMAS

## Overview
Pydantic AI (https://github.com/pydantic/pydantic-ai) — Pydantic-based AI framework. Integrated as `brain/pydantic_ai_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_pydantic_ai_available()` — check if pydantic-ai package is importable
- `pydantic_ai_memory_add(text, namespace)` — add to OKTIMAS memory
- `pydantic_ai_memory_search(query, namespace, k)` — search OKTIMAS memory
- `pydantic_ai_get_info()` — discovery metadata

## Usage
```python
from brain.pydantic_ai_integration import (
    is_pydantic_ai_available, pydantic_ai_memory_add,
    pydantic_ai_memory_search, pydantic_ai_get_info,
)
info = pydantic_ai_get_info()
pydantic_ai_memory_add("Pydantic AI agent response", namespace="pydantic_ai")
```

## Tests
`python -m unittest tests.test_pydantic_ai_integration -v`

## Attribution
Native OKTIMAS wrapper around Pydantic AI concepts. Original framework under MIT license.