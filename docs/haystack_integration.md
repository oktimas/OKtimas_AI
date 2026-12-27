# Haystack Integration — OKTIMAS

## Overview
Haystack (https://github.com/deepset-ai/haystack) — Deepset AI's framework for building LLM applications with search. Integrated as `brain/haystack_integration.py`.

## License
Apache 2.0 — compatible with OKTIMAS.

## Capabilities
- `is_haystack_available()` — check if haystack package is importable
- `haystack_memory_add(text, namespace)` — add to OKTIMAS memory
- `haystack_memory_search(query, namespace, k)` — search OKTIMAS memory
- `haystack_get_info()` — discovery metadata

## Usage
```python
from brain.haystack_integration import (
    is_haystack_available, haystack_memory_add,
    haystack_memory_search, haystack_get_info,
)
info = haystack_get_info()
haystack_memory_add("Haystack document processed", namespace="haystack")
```

## Tests
`python -m unittest tests.test_haystack_integration -v`

## Attribution
Native OKTIMAS wrapper around Haystack concepts. Original framework under Apache 2.0 license.