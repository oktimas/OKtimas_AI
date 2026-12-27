# Google ADK Integration — OKTIMAS

## Overview
Google ADK (https://github.com/google/adk-python) — Google's Agent Development Kit for building AI agents. Integrated as `brain/google_adk_integration.py`.

## License
Apache 2.0 — compatible with OKTIMAS.

## Capabilities
- `is_google_adk_available()` — check if google.adk package is importable
- `create_agent_app(agent_name, **kwargs)` — create Google ADK agent app
- `google_adk_memory_add(text, namespace)` — add to OKTIMAS memory
- `google_adk_memory_search(query, namespace, k)` — search OKTIMAS memory
- `google_adk_get_info()` — discovery metadata

## Usage
```python
from brain.google_adk_integration import (
    is_google_adk_available, create_agent_app,
    google_adk_memory_add, google_adk_memory_search, google_adk_get_info,
)
info = google_adk_get_info()
agent_app = create_agent_app("my_agent", model="gemini-1.5-pro")
google_adk_memory_add("ADK agent created", namespace="google_adk")
```

## Tests
`python -m unittest tests.test_google_adk_integration -v`

## Attribution
Native OKTIMAS wrapper around Google ADK concepts. Original SDK under Apache 2.0 license.