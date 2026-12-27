# HumanLayer Integration — OKTIMAS

## Overview
HumanLayer (https://github.com/humanlayer/humanlayer) — human-in-the-loop approval workflows for AI agents. Integrated as `brain/humanlayer_integration.py`.

## License
Apache-2.0 — compatible with OKTIMAS.

## Capabilities
- `is_humanlayer_available()` — check if humanlayer SDK is importable
- `request_approval(agent_id, action, context, timeout_seconds)` — request human approval
- `check_approval(approval_id)` — check approval status
- `approve(approval_id, decided_by)` — approve a pending request
- `reject(approval_id, decided_by, reason)` — reject a pending request
- `list_pending(agent_id)` — list pending approval requests
- `humanlayer_memory_add(text, namespace)` — add to OKTIMAS memory
- `humanlayer_memory_search(query, namespace, k)` — search OKTIMAS memory
- `humanlayer_get_info()` — discovery metadata

## Usage
```python
from brain.humanlayer_integration import (
    is_humanlayer_available, request_approval, check_approval,
    approve, reject, list_pending,
    humanlayer_memory_add, humanlayer_memory_search, humanlayer_get_info,
)

info = humanlayer_get_info()

# Request approval for a sensitive action
result = request_approval(
    agent_id="coding_agent",
    action="deploy_to_production",
    context={"environment": "production", "version": "1.2.3"},
    timeout_seconds=600
)

# Check status
status = check_approval(result["approval_id"])

# Approve or reject
approve(result["approval_id"], decided_by="hassan")
# or: reject(result["approval_id"], decided_by="hassan", reason="needs review")

# List pending
pending = list_pending()
```

## Tests
`python -m unittest tests.test_humanlayer_integration -v`

## Attribution
Native OKTIMAS wrapper around HumanLayer concepts. Original framework under Apache-2.0 license.