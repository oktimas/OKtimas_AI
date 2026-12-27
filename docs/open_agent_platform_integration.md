# Open Agent Platform Integration — OKTIMAS

## Overview
Open Agent Platform (https://github.com/langchain-ai/open-agent-platform) — open agent platform framework. Integrated as `brain/open_agent_platform_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_open_agent_platform_available()` — check if framework is available
- `open_agent_platform_get_info()` — discovery metadata

## Usage
```python
from brain.open_agent_platform_integration import (
    is_open_agent_platform_available, open_agent_platform_get_info,
)
info = open_agent_platform_get_info()
```

## Tests
`python -m unittest tests.test_open_agent_platform_integration -v`

## Attribution
Native OKTIMAS wrapper around Open Agent Platform concepts.