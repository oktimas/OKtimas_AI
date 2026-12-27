# MetaGPT Integration — OKTIMAS

## Overview
MetaGPT (https://github.com/geekan/MetaGPT) — multi-agent framework for software project management. Integrated as `brain/metagpt_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_metagpt_available()` — check if metagpt package is importable
- `metagpt_get_info()` — return integration info
- `metagpt_initiate(project_description, project_type)` — initiate a software project
- `metagpt_memory_add(text, namespace)` — add to OKTIMAS memory
- `metagpt_memory_search(query, namespace, k)` — search OKTIMAS memory

## Usage
```python
from brain.metagpt_integration import (
    is_metagpt_available, metagpt_get_info, metagpt_initiate,
    metagpt_memory_add, metagpt_memory_search,
)
info = metagpt_get_info()
result = metagpt_initiate("E-commerce website", "software")
metagpt_memory_add("MetaGPT project initiated", namespace="metagpt")
```

## Tests
`python -m unittest tests.test_metagpt_integration -v`

## Attribution
Native OKTIMAS wrapper around MetaGPT concepts. Original framework under MIT license.