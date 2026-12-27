# OpenAI Agents SDK (Python) Integration — OKTIMAS

## Overview
OpenAI Agents SDK (https://github.com/openai/openai-agents-python) is OpenAI's lightweight framework for building agentic applications with built-in tool use, handoffs, guardrails, and tracing.

OKTIMAS wraps the upstream SDK's `Agent`, `function_tool`, and `Runner` APIs in `brain/openai_agents_integration.py`. It imports the installed package rather than vendoring duplicate upstream code.

## License
**MIT License** — compatible with OKTIMAS's MIT license. Upstream source is not copied, so no upstream license file needs to be reproduced in this adapter. The SDK dependency is already declared in `requirements.txt` and locked as `openai-agents==0.24.0`.

## Location
- Integration module: `brain/openai_agents_integration.py`
- Legacy import compatibility: `brain/openai_agents_sdk_integration.py` (delegates to the canonical adapter)
- Focused offline tests: `tests/test_openai_agents_native.py`
- Registry: `brain/tool_registry.py`

## Capabilities
| Function | Description |
|---|---|
| `is_available()` | Check if openai-agents SDK is importable |
| `make_agent(name, instructions, tools, **options)` | Create a native SDK Agent, including native model, handoff, and guardrail options |
| `tool(fn, **options)` | Decorator/factory for SDK function tools |
| `run_sync(agent, prompt, approved=True, **options)` | Synchronous model-provider run; requires explicit user approval |
| `run_async(agent, prompt, approved=True, **options)` | Asynchronous model-provider run; requires explicit user approval |
| `openai_agents_memory_add(text, namespace)` | Add text to OKTIMAS memory layer |
| `openai_agents_memory_search(query, namespace, k)` | Search OKTIMAS memory layer |
| `openai_agents_get_info()` | Return discovery metadata for registry |

## Usage
```python
from brain.openai_agents_integration import (
    is_available,
    make_agent,
    tool,
    run_sync,
    openai_agents_memory_add,
    openai_agents_memory_search,
    openai_agents_get_info,
)

if not is_available():
    raise RuntimeError(openai_agents_get_info()["load_error"])

@tool
def answer_with_local_policy(question: str) -> str:
    """Use a project-specific function as an SDK tool."""
    return f"Review requested: {question}"

agent = make_agent(
    name="assistant",
    instructions="You are a helpful assistant that responds in Roman Urdu.",
    tools=[answer_with_local_policy],
    model="gpt-4.1-mini",
)

# Provider execution sends the prompt outside the device and may incur cost.
# Obtain the user's approval before setting approved=True.
# result = run_sync(agent, "Kya haal hai?", approved=True)

# Memory
openai_agents_memory_add("User prefers Roman Urdu", namespace="user_prefs")
results = openai_agents_memory_search("Urdu", namespace="user_prefs", k=3)
```

## Registry Registration
The `openai_agents` entry in `brain/tool_registry.py` is lazy-bound and exposes `info`, `add_memory`, and `search_memory` operations. The SDK runner is available through the Python adapter, not as an implicit registry action: model-provider requests require explicit approval and can send prompt/tool data externally. Tracing is disabled per run by default; a caller-supplied native `run_config` is respected.

## Tests
Run: `python -m unittest discover -s tests -p test_openai_agents_native.py`

The focused tests mock provider execution and make no network/API calls.

## Attribution
This integration is a native OKTIMAS wrapper around OpenAI Agents SDK concepts. The original SDK remains under its MIT license. OKTIMAS does not modify or redistribute SDK source code; it only imports the package when available.