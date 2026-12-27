# Vercel AI SDK Integration — OKTIMAS

## Overview
Vercel AI SDK (https://github.com/vercel/ai) — React hooks and utilities for building AI-powered UIs. Integrated as `brain/vercel_ai_sdk_integration.py`.

## License
Apache 2.0 — compatible with OKTIMAS.

## Capabilities
- `is_vercel_ai_sdk_available()` — check if Vercel AI SDK is available
- `vercel_ai_sdk_get_info()` — return integration info
- `vercel_ai_sdk_memory_add(text, namespace)` — add memory
- `vercel_ai_sdk_memory_search(query, namespace, k)` — search memory

## Usage
```python
from brain.vercel_ai_sdk_integration import (
    is_vercel_ai_sdk_available, vercel_ai_sdk_get_info,
    vercel_ai_sdk_memory_add, vercel_ai_sdk_memory_search,
)
info = vercel_ai_sdk_get_info()
vercel_ai_sdk_memory_add("Vercel AI SDK integration loaded", namespace="vercel_ai_sdk")
```

## Tests
`python -m unittest tests.test_vercel_ai_sdk_integration -v`

## Attribution
Native OKTIMAS wrapper around Vercel AI SDK concepts. Original SDK under Apache 2.0 license.