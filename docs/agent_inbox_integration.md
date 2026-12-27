# Agent Inbox Integration — OKTIMAS

## Overview
Agent Inbox (https://github.com/langchain-ai/agent-inbox) — inbox/message system for AI agents. Integrated as `brain/agent_inbox_integration.py`.

## License
MIT License — compatible with OKTIMAS.

## Capabilities
- `is_agent_inbox_available()` — check if framework is available
- `agent_inbox_get_info()` — discovery metadata

## Usage
```python
from brain.agent_inbox_integration import (
    is_agent_inbox_available, agent_inbox_get_info,
)
info = agent_inbox_get_info()
```

## Tests
`python -m unittest tests.test_agent_inbox_integration -v`

## Attribution
Native OKTIMAS wrapper around Agent Inbox concepts.