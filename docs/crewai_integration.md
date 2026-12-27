# CrewAI Integration — OKTIMAS

## Overview

OKTIMAS has two distinct CrewAI paths:

- `brain/crewai_layer.py` is the stdlib-only offline native layer, with its own
  tested Crew/Flow execution model.
- `brain/crewai_integration.py` is an optional adapter to the official
  `crewai` Python SDK. It constructs real SDK `Agent`, `Task`, and `Crew`
  instances when that dependency is installed.

The official adapter does not vendor upstream code. Its SDK Crew constructor
does not execute tasks or contact a model provider; callers explicitly decide
when to invoke the returned Crew.

## License and dependencies

The upstream CrewAI repository is MIT-licensed. The optional `crewai` package
is declared in `requirements.txt`; no dependency installation is performed by
this adapter. A compatible runtime dependency set is required to use the SDK
path. The offline native layer remains available independently.

## SDK adapter capabilities

- `is_crewai_available()` — check optional SDK import availability
- `create_crew(agents, tasks, process=None, verbose=False)` — construct a
  native CrewAI `Crew` from SDK instances or configuration mappings
- `crewai_memory_add(text, namespace)` — add to OKTIMAS memory
- `crewai_memory_search(query, namespace, k)` — search OKTIMAS memory
- `crewai_get_info()` — discovery metadata

Agent mappings use CrewAI `Agent` fields, including `role`, `goal`, and
`backstory`. Task mappings use CrewAI `Task` fields. A task may refer to a
configured agent by its role/name. Unknown agent references and invalid
configurations raise explicit errors rather than returning a fake crew.

```python
from brain.crewai_integration import create_crew

crew = create_crew(
    agents=[{
        "role": "Researcher",
        "goal": "Find reliable facts",
        "backstory": "Experienced research analyst",
    }],
    tasks=[{
        "description": "Research the requested topic",
        "expected_output": "A concise, sourced summary",
        "agent": "Researcher",
    }],
    process="sequential",
)

# Explicit execution can make provider calls, so invoke only when configured
# and intended:
# result = crew.kickoff()
```

## Registry

The `crewai` tool exposes OKTIMAS's offline native layer. The optional SDK
adapter is imported directly from `brain.crewai_integration`; creating a Crew
is not exposed as an automatic tool action because it returns a live SDK object
and task execution may invoke external model providers.

## Tests

`python scripts/run_tests.py tests.test_crewai_integration`

The adapter tests mock SDK constructors and make no provider/network requests.
