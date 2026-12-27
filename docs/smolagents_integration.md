# smolagents Integration — OKTIMAS

## Overview
smolagents (https://github.com/huggingface/smolagents) — HuggingFace's framework for simple agent implementations. Integrated as `brain/smolagents_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_smolagents_available()` — check if smolagents package is importable
- `create_agent(code_wrapper, **kwargs)` — create a smolagents CodeAgent
- `smolagents_memory_add(text, namespace)` — add to OKTIMAS memory
- `smolagents_memory_search(query, namespace, k)` — search OKTIMAS memory
- `smolagents_get_info()` — discovery metadata

## Usage
```python
from brain.smolagents_integration import (
    is_smolagents_available, create_agent,
    smolagents_memory_add, smolagents_memory_search, smolagents_get_info,
)
info = smolagents_get_info()
agent = create_agent(tools=[], model=None)
smolagents_memory_add("smolagents agent created", namespace="smolagents")
```

## Tests
`python -m unittest tests.test_smolagents_integration -v`

## Attribution
Native OKTIMAS wrapper around smolagents concepts. Original framework under MIT license.