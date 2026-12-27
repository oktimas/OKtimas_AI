# LlamaIndex Integration — OKTIMAS

## Overview
LlamaIndex (https://github.com/run-llama/llama_index) — data framework for indexing and querying. Integrated as `brain/llamaindex_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_llamaindex_available()` — check if llama-index package is importable
- `get_llamaindex_status()` — status string
- `llamaindex_memory_add(text, namespace)` — add to OKTIMAS memory
- `llamaindex_memory_search(query, namespace, k)` — search OKTIMAS memory
- `llamaindex_get_info()` — discovery metadata
- `llamaindex_record_output(agent_label, task, output)` — record output for cross-agent recall

## Usage
```python
from brain.llamaindex_integration import (
    is_llamaindex_available, llamaindex_memory_add,
    llamaindex_memory_search, llamaindex_get_info,
    llamaindex_record_output,
)
info = llamaindex_get_info()
llamaindex_memory_add("LlamaIndex document indexed", namespace="llamaindex_docs")
llamaindex_record_output("retriever", "query1", "retrieved results")
```

## Tests
`python -m unittest tests.test_llamaindex_integration -v`

## Attribution
Native OKTIMAS wrapper around LlamaIndex concepts. Original framework under MIT license.