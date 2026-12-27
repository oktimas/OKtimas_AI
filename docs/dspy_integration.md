# DSPy Integration — OKTIMAS

## Overview
DSPy (https://github.com/stanfordnlp/dspy) — Stanford's framework for programming language models with declarative prompts and optimization. Integrated as `brain/dspy_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_dspy_available()` — check if dspy package is importable
- `dspy_memory_add(text, namespace)` — add to OKTIMAS memory
- `dspy_memory_search(query, namespace, k)` — search OKTIMAS memory
- `dspy_get_info()` — discovery metadata

## Usage
```python
from brain.dspy_integration import (
    is_dspy_available, dspy_memory_add,
    dspy_memory_search, dspy_get_info,
)
info = dspy_get_info()
dspy_memory_add("DSPy module compiled", namespace="dspy")
```

## Tests
`python -m unittest tests.test_dspy_integration -v`

## Attribution
Native OKTIMAS wrapper around DSPy concepts. Original framework under MIT license.