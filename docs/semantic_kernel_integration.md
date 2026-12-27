# Semantic Kernel Integration — OKTIMAS

## Overview
Semantic Kernel (https://github.com/microsoft/semantic-kernel) — Microsoft's SDK for building AI agents with plugins and skills. Integrated as `brain/semantic_kernel_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_semantic_kernel_available()` — check if semantic_kernel package is importable
- `create_kernel(**plugins)` — create a Semantic Kernel kernel
- `semantic_kernel_memory_add(text, namespace)` — add to OKTIMAS memory
- `semantic_kernel_memory_search(query, namespace, k)` — search OKTIMAS memory
- `semantic_kernel_get_info()` — discovery metadata

## Usage
```python
from brain.semantic_kernel_integration import (
    is_semantic_kernel_available, create_kernel,
    semantic_kernel_memory_add, semantic_kernel_memory_search,
    semantic_kernel_get_info,
)
info = semantic_kernel_get_info()
kernel = create_kernel(my_plugin=my_plugin_obj)
semantic_kernel_memory_add("SK plugin registered", namespace="semantic_kernel")
```

## Tests
`python -m unittest tests.test_sk_layer -v` (tests house `sk_layer` implementation)

## Attribution
Native OKTIMAS wrapper around Semantic Kernel concepts. Original SDK under MIT license.