# AutoGen AgentChat Integration — OKTIMAS

## Overview

The optional `autogen-agentchat` package exposes Microsoft's AgentChat
multi-agent API through `brain/autogen_integration.py`. This adapter uses the
official `autogen_agentchat` import namespace, not the unrelated or legacy
`autogen` namespace.

## License and maintenance

The AgentChat package code is MIT licensed and compatible with OKTIMAS. The
upstream repository's non-code content uses CC BY 4.0. This adapter does not
vendor upstream source or documentation. Preserve the package license notice
when redistributing the dependency.

The upstream repository is archived and no longer maintained. Its maintainers
recommend the Microsoft Agent Framework for new production systems. AutoGen
support here is compatibility/integration support, not a recommendation to
deploy the archived framework in a new production system.

## Capabilities

- `is_autogen_available()` — check whether the AgentChat API is importable
- `get_autogen_status()` — availability and upstream maintenance status
- `create_agent_conversation(config)` — create an AgentChat assistant using a
  `model_client`, or an OpenAI model name
- `autogen_memory_add(text, namespace)` — add to OKTIMAS memory
- `autogen_memory_search(query, namespace, k)` — search OKTIMAS memory
- `autogen_get_info()` — discovery metadata
- `autogen_record_output(agent_label, task, output)` — record output for
  cross-agent recall

## Usage

Pass an AutoGen model client directly:

```python
from autogen_ext.models.openai import OpenAIChatCompletionClient
from brain.autogen_integration import create_agent_conversation

model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
agent = create_agent_conversation({
    "name": "assistant",
    "model_client": model_client,
    "system_message": "You are an assistant for OKTIMAS.",
})
```

Or pass a model name; this convenience requires the optional
`autogen-ext[openai]` dependency:

```python
from brain.autogen_integration import create_agent_conversation

agent = create_agent_conversation(
    "gpt-4o-mini",
    system_message="You are an assistant for OKTIMAS.",
)
```

Configure provider credentials through the normal secure environment or
credential store; do not put keys in source code.

## Tests

`python scripts/run_tests.py tests.test_autogen_integration`

## Attribution

Microsoft AutoGen AgentChat package:
https://github.com/microsoft/autogen/tree/main/python/packages/autogen-agentchat
